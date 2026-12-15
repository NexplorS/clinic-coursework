from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from core.permissions import IsOwnerOrStaff, user_can
from .filters import AppointmentFilter
from .models import Appointment, Review
from .serializers import AppointmentSerializer, ReviewSerializer


def past_condition():
    """
    Условие «приём уже прошёл»:
    дата раньше сегодняшней ИЛИ сегодня, но время уже наступило.
    """
    now = timezone.localtime()
    return Q(date__lt=now.date()) | Q(date=now.date(), time__lte=now.time())


def get_appointments(user):
    """Сотрудник регистратуры видит все записи, пациент - только свои."""
    queryset = Appointment.objects.select_related('doctor__specialty', 'patient', 'review')
    if user_can(user, 'appointments.view_appointment'):
        return queryset
    return queryset.filter(patient=user)


# ---------------------------------------- ЗАПИСИ НА ПРИЁМ ----------------------------------------

class AppointmentSettings:
    """Общие настройки для всех view с записями: сериализатор, права, фильтры, поиск, сортировка."""
    serializer_class = AppointmentSerializer
    permission_classes = [IsOwnerOrStaff]
    filterset_class = AppointmentFilter                      # ?doctor=1  ?patient=5  ?date=2026-12-15
    search_fields = ['reason', 'doctor__last_name', 'patient__last_name']
    ordering_fields = ['date', 'time', 'created_at']

    def get_queryset(self):
        return get_appointments(self.request.user)


class AppointmentListView(AppointmentSettings, generics.ListCreateAPIView):
    """
    GET  /api/v1/appointments/ - мои записи (сотрудник видит все)
    POST /api/v1/appointments/ - записаться: doctor, date, time, reason
    """

    def perform_create(self, serializer):
        # пациент записывает только себя - берём его из JWT-токена
        serializer.save(patient=self.request.user)


class AppointmentDetailView(AppointmentSettings, generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/v1/appointments/{id}/ - одна запись
    PUT    /api/v1/appointments/{id}/ - изменить запись полностью
    PATCH  /api/v1/appointments/{id}/ - перенести время / поменять причину
    DELETE /api/v1/appointments/{id}/ - отменить (удалить) запись
    """

    def check_can_modify(self, appointment, message):
        """Пациент может менять и отменять только будущие записи. Сотрудник с правами - любые."""
        is_staff_action = appointment.patient != self.request.user
        if appointment.is_past and not is_staff_action:
            raise PermissionDenied(message)

    def perform_update(self, serializer):
        self.check_can_modify(serializer.instance, _('Нельзя изменить прошедший приём.'))
        serializer.save()

    def perform_destroy(self, instance):
        self.check_can_modify(instance, _('Нельзя отменить прошедший приём.'))
        instance.delete()


class AppointmentUpcomingView(AppointmentSettings, generics.ListAPIView):
    """GET /api/v1/appointments/upcoming/ - предстоящие приёмы (ближайшие сверху)."""

    def get_queryset(self):
        return get_appointments(self.request.user).exclude(past_condition()).order_by('date', 'time')


class AppointmentHistoryView(AppointmentSettings, generics.ListAPIView):
    """GET /api/v1/appointments/history/ - история посещений (последние сверху)."""

    def get_queryset(self):
        return get_appointments(self.request.user).filter(past_condition()).order_by('-date', '-time')


class AppointmentReviewView(generics.CreateAPIView):
    """
    POST /api/v1/appointments/{id}/review/ - оценка за прошедший приём:
    rating от 1 до 5 и необязательный comment.
    Чужой приём оценить нельзя - это проверяет permission IsOwnerOrStaff.
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsOwnerOrStaff]

    def get_queryset(self):
        return get_appointments(self.request.user)

    def create(self, request, *args, **kwargs):
        appointment = self.get_object()   # запись по {id} из адреса + проверка прав на неё

        if not appointment.is_past:
            raise ValidationError({'detail': _('Оценить приём можно только после того, как он прошёл.')})
        if Review.objects.filter(appointment=appointment).exists():
            raise ValidationError({'detail': _('Вы уже оценили этот приём. Оценку можно изменить в отзывах.')})

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(appointment=appointment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ---------------------------------------- ОЦЕНКИ ЗА ПРИЁМ ----------------------------------------

def get_reviews(user):
    """Сотрудник с правом просмотра видит все оценки, пациент - только свои."""
    queryset = Review.objects.select_related('appointment__doctor', 'appointment__patient')
    if user_can(user, 'appointments.view_review'):
        return queryset
    return queryset.filter(appointment__patient=user)


class ReviewListView(generics.ListAPIView):
    """
    GET /api/v1/reviews/ - мои оценки (сотрудник видит все)
        ?appointment__doctor=1  ?rating=5  - фильтры
    Создать оценку здесь нельзя: только через /api/v1/appointments/{id}/review/
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsOwnerOrStaff]
    filterset_fields = ['appointment__doctor', 'rating']
    ordering_fields = ['rating', 'created_at']

    def get_queryset(self):
        return get_reviews(self.request.user)


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET         /api/v1/reviews/{id}/ - одна оценка
    PUT / PATCH /api/v1/reviews/{id}/ - изменить свою оценку
    DELETE      /api/v1/reviews/{id}/ - удалить (пациент - свою, сотрудник с правом - любую)
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsOwnerOrStaff]

    def get_queryset(self):
        return get_reviews(self.request.user)
