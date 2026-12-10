from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import Doctor, Specialty


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ['id', 'name', 'description']


class DoctorSerializer(serializers.ModelSerializer):
    """Врач. Средняя оценка и число отзывов считаются во view через annotate.
    У только что созданного врача их нет - тогда отдаём null и 0."""
    full_name = serializers.CharField(read_only=True)
    specialty_name = serializers.CharField(source='specialty.name', read_only=True)
    rating = serializers.FloatField(read_only=True, allow_null=True)
    reviews_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Doctor
        fields = ['id', 'last_name', 'first_name', 'middle_name', 'full_name',
                  'specialty', 'specialty_name', 'experience', 'cabinet', 'description',
                  'photo', 'work_start', 'work_end', 'is_active', 'rating', 'reviews_count']

    def validate(self, attrs):
        # при PATCH часть полей может не прийти - берём их из текущего объекта
        start = attrs.get('work_start', getattr(self.instance, 'work_start', None))
        end = attrs.get('work_end', getattr(self.instance, 'work_end', None))
        if start and end and start >= end:
            raise serializers.ValidationError({'work_end': _('Конец приёма должен быть позже начала.')})
        return attrs

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # округляем среднюю оценку до 1 знака: 4.666 -> 4.7
        if data['rating'] is not None:
            data['rating'] = round(data['rating'], 1)
        return data
