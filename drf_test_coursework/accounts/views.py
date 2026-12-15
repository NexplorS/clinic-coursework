from django.db.models import Count
from rest_framework import generics
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny, IsAuthenticated

from appointments.models import Appointment
from appointments.serializers import AppointmentSerializer
from core.permissions import StaffModelPermissions
from .models import PatientProfile
from .serializers import MeSerializer, PatientSerializer, RegisterSerializer


# ---------------------------------------- РЕГИСТРАЦИЯ И ЛИЧНЫЙ КАБИНЕТ ----------------------------------------

class RegisterView(generics.CreateAPIView):
    """
    POST /api/v1/auth/register/ - регистрация пациента.
    Доступно без авторизации. После регистрации клиент получает токены через /api/v1/auth/login/
    """
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    """
    Личный кабинет текущего пользователя.
    GET   /api/v1/auth/me/ - мои данные
    PUT   /api/v1/auth/me/ - изменить все данные
    PATCH /api/v1/auth/me/ - изменить часть данных
    """
    serializer_class = MeSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # у администратора, созданного через createsuperuser, профиля нет - создаём пустой
        PatientProfile.objects.get_or_create(user=self.request.user)
        return self.request.user


# ---------------------------------------- ПАЦИЕНТЫ (ДЛЯ АДМИНИСТРАТОРА) ----------------------------------------

def get_patients():
    """Все пациенты клиники и число их записей. Сотрудники клиники - не пациенты, их не показываем."""
    return (PatientProfile.objects
            .filter(user__is_staff=False)
            .select_related('user')
            .annotate(appointments_count=Count('user__appointments'))
            .order_by('user__last_name', 'user__first_name'))


class PatientListView(generics.ListAPIView):
    """
    GET /api/v1/patients/                    - все пациенты (сотрудник с правом accounts.view_patientprofile)
        ?search=Иванов                       - поиск по фамилии, имени, логину, телефону
        ?ordering=-appointments_count        - сортировка (по фамилии или числу записей)
    """
    serializer_class = PatientSerializer
    permission_classes = [StaffModelPermissions]
    # фильтры подключены в settings.py (DEFAULT_FILTER_BACKENDS), здесь только поля
    search_fields = ['user__last_name', 'user__first_name', 'user__username', 'phone']
    ordering_fields = ['user__last_name', 'appointments_count']

    def get_queryset(self):
        return get_patients()


class PatientDetailView(generics.RetrieveAPIView):
    """GET /api/v1/patients/{id}/ - один пациент."""
    serializer_class = PatientSerializer
    permission_classes = [StaffModelPermissions]

    def get_queryset(self):
        return get_patients()


class PatientAppointmentsView(generics.ListAPIView):
    """
    GET /api/v1/patients/{id}/appointments/ - история посещений пациента (с оценками, если они есть).
    Нужно право просмотра записей: appointments.view_appointment.
    """
    serializer_class = AppointmentSerializer
    permission_classes = [StaffModelPermissions]

    def get_queryset(self):
        patient = get_object_or_404(get_patients(), pk=self.kwargs['pk'])
        return (Appointment.objects
                .filter(patient=patient.user)
                .select_related('doctor__specialty', 'patient', 'review'))
