from datetime import date

from django.db.models import Avg, Count, ProtectedError
from django.utils.translation import gettext_lazy as _
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, DjangoModelPermissionsOrAnonReadOnly
from rest_framework.response import Response

from appointments.models import Appointment, Review
from appointments.serializers import AppointmentSerializer, ReviewSerializer
from appointments.utils import get_free_slots
from core.permissions import user_can
from .models import Doctor, Specialty
from .serializers import DoctorSerializer, SpecialtySerializer


# ---------------------------------------- СПЕЦИАЛЬНОСТИ ----------------------------------------

class SpecialtyViewSet(viewsets.ModelViewSet):
    """
    Специальности врачей.
    Смотреть могут все, изменять - сотрудники с правами на модель Specialty.
    """
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = None  # специальностей немного - отдаём списком для <select>
    search_fields = ['name']


# ---------------------------------------- ВРАЧИ ----------------------------------------

class DoctorViewSet(viewsets.ModelViewSet):
    """
    Врачи клиники.
    GET    /api/v1/doctors/                       - список
           ?specialty=1                           - врачи одной специальности (DjangoFilterBackend)
           ?search=Иванов                         - поиск по ФИО и специальности (SearchFilter)
           ?ordering=-rating                      - сортировка: -rating, -experience, last_name (OrderingFilter)
    GET    /api/v1/doctors/{id}/                  - один врач
    POST / PUT / PATCH / DELETE                   - только сотрудники с правами на модель Doctor
    GET    /api/v1/doctors/{id}/free-slots/?date= - свободное время для записи
    GET    /api/v1/doctors/{id}/reviews/          - оценки и отзывы о враче
    GET    /api/v1/doctors/{id}/appointments/     - история приёмов врача (для администратора)
    """
    serializer_class = DoctorSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    filterset_fields = ['specialty']
    search_fields = ['last_name', 'first_name', 'middle_name', 'specialty__name']
    ordering_fields = ['last_name', 'experience', 'rating']

    def get_queryset(self):
        # средняя оценка и количество отзывов считаются одним запросом
        queryset = (Doctor.objects
                    .select_related('specialty')
                    .annotate(rating=Avg('appointments__review__rating'),
                              reviews_count=Count('appointments__review'))
                    .order_by('last_name', 'first_name'))

        # пациенты видят только тех врачей, которые сейчас ведут приём
        if not user_can(self.request.user, 'doctors.change_doctor'):
            queryset = queryset.filter(is_active=True)
        return queryset

    def destroy(self, request, *args, **kwargs):
        """Врача с историей приёмов удалить нельзя (on_delete=PROTECT) - сообщаем об этом понятно."""
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': _('У врача есть записи пациентов. Снимите галочку «Ведёт приём» вместо удаления.')},
                status=status.HTTP_400_BAD_REQUEST,
            )

    @action(detail=True, methods=['get'], url_path='free-slots', permission_classes=[AllowAny])
    def free_slots(self, request, pk=None):
        """Свободное время врача на выбранную дату. Пример: /api/v1/doctors/1/free-slots/?date=2026-12-15"""
        doctor = self.get_object()
        try:
            day = date.fromisoformat(request.query_params.get('date', ''))
        except ValueError:
            return Response({'detail': _('Укажите дату в формате ГГГГ-ММ-ДД, например ?date=2026-12-15')},
                            status=status.HTTP_400_BAD_REQUEST)

        slots = get_free_slots(doctor, day)
        return Response({
            'doctor': doctor.id,
            'date': day,
            'slots': [slot.strftime('%H:%M') for slot in slots],
        })

    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def reviews(self, request, pk=None):
        """Отзывы о враче - видны всем посетителям сайта."""
        doctor = self.get_object()
        queryset = (Review.objects
                    .filter(appointment__doctor=doctor)
                    .select_related('appointment__patient', 'appointment__doctor')
                    .order_by('-appointment__date', '-appointment__time'))
        page = self.paginate_queryset(queryset)
        serializer = ReviewSerializer(page, many=True, context=self.get_serializer_context())
        return self.get_paginated_response(serializer.data)

    @action(detail=True, methods=['get'])
    def appointments(self, request, pk=None):
        """История приёмов врача. Доступно только сотрудникам с правом просмотра записей."""
        if not user_can(request.user, 'appointments.view_appointment'):
            return Response({'detail': _('Недостаточно прав.')}, status=status.HTTP_403_FORBIDDEN)

        doctor = self.get_object()
        queryset = (Appointment.objects
                    .filter(doctor=doctor)
                    .select_related('doctor__specialty', 'patient', 'review'))
        page = self.paginate_queryset(queryset)
        serializer = AppointmentSerializer(page, many=True, context=self.get_serializer_context())
        return self.get_paginated_response(serializer.data)
