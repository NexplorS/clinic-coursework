from django.db.models import Count, Q
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated

from appointments.models import Appointment
from appointments.serializers import AppointmentSerializer
from core.permissions import StaffModelPermissions
from .models import PatientProfile
from .serializers import MeSerializer, PatientSerializer, RegisterSerializer


# ---------------------------------------- РЕГИСТРАЦИЯ И ЛИЧНЫЙ КАБИНЕТ ----------------------------------------

class RegisterView(generics.CreateAPIView):
    """
    POST /api/auth/register/ - регистрация пациента.
    Доступно без авторизации. После регистрации клиент получает токены через /api/auth/login/
    """
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    """
    Личный кабинет текущего пользователя.
    GET   /api/auth/me/ - мои данные
    PUT   /api/auth/me/ - изменить все данные
    PATCH /api/auth/me/ - изменить часть данных
    """
    serializer_class = MeSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # у администратора, созданного через createsuperuser, профиля нет - создаём пустой
        PatientProfile.objects.get_or_create(user=self.request.user)
        return self.request.user


# ---------------------------------------- ПАЦИЕНТЫ (ДЛЯ АДМИНИСТРАТОРА) ----------------------------------------

class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Список пациентов клиники - только для сотрудников с правом accounts.view_patientprofile.
    GET /api/patients/                    - все пациенты (поиск: ?search=Иванов)
    GET /api/patients/{id}/               - один пациент
    GET /api/patients/{id}/appointments/  - история посещений пациента
    """
    serializer_class = PatientSerializer
    permission_classes = [StaffModelPermissions]

    def get_queryset(self):
        # сотрудники клиники - не пациенты, их в списке не показываем
        queryset = (PatientProfile.objects
                    .filter(user__is_staff=False)
                    .select_related('user')
                    .annotate(appointments_count=Count('user__appointments'))
                    .order_by('user__last_name', 'user__first_name'))

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(user__last_name__icontains=search) |
                Q(user__first_name__icontains=search) |
                Q(user__username__icontains=search) |
                Q(phone__icontains=search)
            )
        return queryset

    @action(detail=True, methods=['get'])
    def appointments(self, request, pk=None):
        """История посещений конкретного пациента (с оценками, если они есть)."""
        patient = self.get_object()
        queryset = (Appointment.objects
                    .filter(patient=patient.user)
                    .select_related('doctor__specialty', 'patient', 'review'))

        page = self.paginate_queryset(queryset)
        serializer = AppointmentSerializer(page, many=True, context=self.get_serializer_context())
        return self.get_paginated_response(serializer.data)
