from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import Appointment, Review
from .utils import get_busy_times, get_day_slots


class ReviewSerializer(serializers.ModelSerializer):
    """Оценка за приём. Врача и дату берём из записи, чтобы клиенту не делать лишних запросов."""
    doctor = serializers.IntegerField(source='appointment.doctor.id', read_only=True)
    doctor_name = serializers.CharField(source='appointment.doctor.full_name', read_only=True)
    appointment_date = serializers.DateField(source='appointment.date', read_only=True)
    patient_name = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ['id', 'appointment', 'doctor', 'doctor_name', 'appointment_date',
                  'patient_name', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'appointment', 'created_at']

    def get_patient_name(self, obj):
        # в публичных отзывах показываем только имя пациента, без фамилии
        patient = obj.appointment.patient
        return patient.first_name or patient.username


class AppointmentSerializer(serializers.ModelSerializer):
    """Запись на приём. Пациента не передаём - он берётся из токена во view."""
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    doctor_specialty = serializers.CharField(source='doctor.specialty.name', read_only=True)
    doctor_cabinet = serializers.CharField(source='doctor.cabinet', read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    review = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = ['id', 'patient', 'patient_name', 'doctor', 'doctor_name', 'doctor_specialty',
                  'doctor_cabinet', 'date', 'time', 'reason', 'is_past', 'review', 'created_at']
        read_only_fields = ['id', 'patient', 'created_at']
        # проверку «время уже занято» делаем сами в validate() с понятным текстом ошибки
        validators = []

    def get_patient_name(self, obj):
        return obj.patient.get_full_name() or obj.patient.username

    def get_review(self, obj):
        # у записи может ещё не быть оценки
        review = getattr(obj, 'review', None)
        if review is None:
            return None
        return {'id': review.id, 'rating': review.rating, 'comment': review.comment}

    def validate_reason(self, value):
        if not value.strip():
            raise serializers.ValidationError(_('Напишите причину посещения.'))
        return value.strip()

    def validate(self, attrs):
        """Главные правила записи на приём."""
        # при PATCH могут прийти не все поля - недостающие берём из текущей записи
        doctor = attrs.get('doctor', getattr(self.instance, 'doctor', None))
        day = attrs.get('date', getattr(self.instance, 'date', None))
        time = attrs.get('time', getattr(self.instance, 'time', None))
        exclude_id = self.instance.id if self.instance else None

        # 1. Врач должен вести приём
        if not doctor.is_active:
            raise serializers.ValidationError({'doctor': _('Этот врач сейчас не ведёт приём.')})

        # 2. Нельзя записаться в прошлое и слишком далеко вперёд
        today = timezone.localdate()
        if day < today:
            raise serializers.ValidationError({'date': _('Нельзя записаться на прошедшую дату.')})
        if day > today + timedelta(days=settings.APPOINTMENT_DAYS_AHEAD):
            raise serializers.ValidationError(
                {'date': _('Записаться можно не дальше чем на %(days)s дней вперёд.')
                 % {'days': settings.APPOINTMENT_DAYS_AHEAD}})

        # 3. Время должно совпадать с одним из слотов врача (рабочие часы, шаг 30 минут)
        day_slots = get_day_slots(doctor, day)
        if not day_slots:
            raise serializers.ValidationError({'date': _('В этот день клиника не работает.')})
        if time not in day_slots:
            raise serializers.ValidationError(
                {'time': _('Врач принимает с %(start)s до %(end)s, выберите время из списка свободных.')
                 % {'start': f'{doctor.work_start:%H:%M}', 'end': f'{doctor.work_end:%H:%M}'}})

        # 4. Сегодня нельзя выбрать время, которое уже прошло
        now = timezone.localtime()
        if day == now.date() and time <= now.time():
            raise serializers.ValidationError({'time': _('Это время уже прошло.')})

        # 5. Время не должно быть занято другим пациентом
        if time in get_busy_times(doctor, day, exclude_id):
            raise serializers.ValidationError({'time': _('Это время уже занято, выберите другое.')})

        # 6. У пациента не может быть двух приёмов в одно время
        patient = self.instance.patient if self.instance else self.context['request'].user
        same_time = Appointment.objects.filter(patient=patient, date=day, time=time)
        if exclude_id:
            same_time = same_time.exclude(id=exclude_id)
        if same_time.exists():
            raise serializers.ValidationError({'time': _('У вас уже есть запись на это время.')})

        return attrs
