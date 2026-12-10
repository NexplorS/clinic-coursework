from django.db.models import Q
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from core.permissions import IsOwnerOrStaff, user_can
from .models import Appointment, Review
from .serializers import AppointmentSerializer, ReviewSerializer


def past_condition():
    """
    Условие «приём уже прошёл»:
    дата раньше сегодняшней ИЛИ сегодня, но время уже наступило.
    """
    now = timezone.localtime()
    return Q(date__lt=now.date()) | Q(date=now.date(), time__lte=now.time())


class AppointmentViewSet(viewsets.ModelViewSet):
    """
    Записи на приём.
    GET    /api/appointments/               - мои записи (сотрудник видит все, фильтры ?doctor= ?patient= ?date=)
    POST   /api/appointments/               - записаться: doctor, date, time, reason
    GET    /api/appointments/{id}/          - одна запись
    PUT    /api/appointments/{id}/          - изменить запись полностью
    PATCH  /api/appointments/{id}/          - перенести время / поменять причину
    DELETE /api/appointments/{id}/          - отменить (удалить) запись
    GET    /api/appointments/upcoming/      - предстоящие приёмы
    GET    /api/appointments/history/       - история посещений
    POST   /api/appointments/{id}/review/   - поставить оценку за прошедший приём
    """
    serializer_class = AppointmentSerializer
    permission_classes = [IsOwnerOrStaff]

    def get_queryset(self):
        queryset = Appointment.objects.select_related('doctor__specialty', 'patient', 'review')
        user = self.request.user

        if user_can(user, 'appointments.view_appointment'):
            # сотрудник регистратуры видит все записи и может их фильтровать
            params = self.request.query_params
            if params.get('doctor'):
                queryset = queryset.filter(doctor_id=params['doctor'])
            if params.get('patient'):
                queryset = queryset.filter(patient_id=params['patient'])
            if params.get('date'):
                queryset = queryset.filter(date=params['date'])
            return queryset

        # пациент видит только свои записи
        return queryset.filter(patient=user)

    def perform_create(self, serializer):
        # пациент записывает только себя - берём его из JWT-токена
        serializer.save(patient=self.request.user)

    def check_can_modify(self, appointment, action_text):
        """Пациент может менять и отменять только будущие записи. Сотрудник с правами - любые."""
        is_staff_action = appointment.patient != self.request.user
        if appointment.is_past and not is_staff_action:
            raise PermissionDenied(f'Нельзя {action_text} прошедший приём.')

    def perform_update(self, serializer):
        self.check_can_modify(serializer.instance, 'изменить')
        serializer.save()

    def perform_destroy(self, instance):
        self.check_can_modify(instance, 'отменить')
        instance.delete()

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Предстоящие приёмы (ближайшие сверху)."""
        queryset = self.get_queryset().exclude(past_condition()).order_by('date', 'time')
        page = self.paginate_queryset(queryset)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)

    @action(detail=False, methods=['get'])
    def history(self, request):
        """История посещений (последние сверху)."""
        queryset = self.get_queryset().filter(past_condition()).order_by('-date', '-time')
        page = self.paginate_queryset(queryset)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)

    @action(detail=True, methods=['post'], serializer_class=ReviewSerializer)
    def review(self, request, pk=None):
        """Оценка за приём: rating от 1 до 5 и необязательный comment.
        Чужой приём оценить нельзя - это проверяет permission IsOwnerOrStaff."""
        appointment = self.get_object()

        if not appointment.is_past:
            raise ValidationError({'detail': 'Оценить приём можно только после того, как он прошёл.'})
        if Review.objects.filter(appointment=appointment).exists():
            raise ValidationError({'detail': 'Вы уже оценили этот приём. Оценку можно изменить в отзывах.'})

        serializer = ReviewSerializer(data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        serializer.save(appointment=appointment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewViewSet(mixins.ListModelMixin,
                    mixins.RetrieveModelMixin,
                    mixins.UpdateModelMixin,
                    mixins.DestroyModelMixin,
                    viewsets.GenericViewSet):
    """
    Оценки за приём. Создаются через /api/appointments/{id}/review/
    GET    /api/reviews/       - мои оценки (сотрудник видит все, фильтр ?doctor=)
    PUT / PATCH /api/reviews/{id}/ - изменить свою оценку
    DELETE /api/reviews/{id}/  - удалить (пациент - свою, сотрудник с правом - любую)
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsOwnerOrStaff]

    def get_queryset(self):
        queryset = Review.objects.select_related('appointment__doctor', 'appointment__patient')
        user = self.request.user

        if user_can(user, 'appointments.view_review'):
            doctor = self.request.query_params.get('doctor')
            if doctor:
                queryset = queryset.filter(appointment__doctor_id=doctor)
            return queryset

        return queryset.filter(appointment__patient=user)
