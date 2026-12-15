from datetime import date

from django.db.models import Avg, Count, ProtectedError
from django.utils.translation import gettext_lazy as _
from rest_framework import generics, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny, DjangoModelPermissionsOrAnonReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from appointments.models import Appointment, Review
from appointments.serializers import AppointmentSerializer, ReviewSerializer
from appointments.utils import get_free_slots
from core.permissions import StaffModelPermissions, user_can
from .models import Doctor, Specialty
from .serializers import DoctorSerializer, SpecialtySerializer


# ---------------------------------------- СПЕЦИАЛЬНОСТИ ----------------------------------------

class SpecialtyListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/specialties/ - все специальности (смотреть могут все)
    POST /api/v1/specialties/ - добавить (сотрудник с правом doctors.add_specialty)
    """
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = None  # специальностей немного - отдаём списком для <select>
    search_fields = ['name']


class SpecialtyDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET / PUT / PATCH / DELETE /api/v1/specialties/{id}/ - одна специальность."""
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]


# ---------------------------------------- ВРАЧИ ----------------------------------------

def get_doctors(user):
    """
    Врачи со средней оценкой и количеством отзывов (считаются одним запросом).
    Пациенты видят только тех врачей, которые сейчас ведут приём.
    """
    queryset = (Doctor.objects
                .select_related('specialty')
                .annotate(rating=Avg('appointments__review__rating'),
                          reviews_count=Count('appointments__review'))
                .order_by('last_name', 'first_name'))

    if not user_can(user, 'doctors.change_doctor'):
        queryset = queryset.filter(is_active=True)
    return queryset


class DoctorListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/doctors/              - список врачей
         ?specialty=1                  - врачи одной специальности (DjangoFilterBackend)
         ?search=Иванов                - поиск по ФИО и специальности (SearchFilter)
         ?ordering=-rating             - сортировка: -rating, -experience, last_name (OrderingFilter)
    POST /api/v1/doctors/              - добавить врача (сотрудник с правом doctors.add_doctor)
    """
    serializer_class = DoctorSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    filterset_fields = ['specialty']
    search_fields = ['last_name', 'first_name', 'middle_name', 'specialty__name']
    ordering_fields = ['last_name', 'experience', 'rating']

    def get_queryset(self):
        return get_doctors(self.request.user)


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/v1/doctors/{id}/ - один врач
    PUT / PATCH / DELETE         - сотрудник с правами change_doctor / delete_doctor
    """
    serializer_class = DoctorSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]

    def get_queryset(self):
        return get_doctors(self.request.user)

    def destroy(self, request, *args, **kwargs):
        """Врача с историей приёмов удалить нельзя (on_delete=PROTECT) - сообщаем об этом понятно."""
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': _('У врача есть записи пациентов. Снимите галочку «Ведёт приём» вместо удаления.')},
                status=status.HTTP_400_BAD_REQUEST,
            )


class DoctorFreeSlotsView(APIView):
    """
    GET /api/v1/doctors/{id}/free-slots/?date=2026-12-15 - свободное время врача на дату.
    Доступно всем: по этому списку сайт показывает кнопки со временем.
    """
    permission_classes = [AllowAny]

    def get(self, request, pk):
        doctor = get_object_or_404(get_doctors(request.user), pk=pk)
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


class DoctorReviewsView(generics.ListAPIView):
    """GET /api/v1/doctors/{id}/reviews/ - отзывы о враче, видны всем посетителям сайта."""
    serializer_class = ReviewSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        doctor = get_object_or_404(get_doctors(self.request.user), pk=self.kwargs['pk'])
        return (Review.objects
                .filter(appointment__doctor=doctor)
                .select_related('appointment__patient', 'appointment__doctor')
                .order_by('-appointment__date', '-appointment__time'))


class DoctorAppointmentsView(generics.ListAPIView):
    """
    GET /api/v1/doctors/{id}/appointments/ - история приёмов врача.
    Только для сотрудников с правом просмотра записей (appointments.view_appointment).
    """
    serializer_class = AppointmentSerializer
    permission_classes = [StaffModelPermissions]

    def get_queryset(self):
        doctor = get_object_or_404(get_doctors(self.request.user), pk=self.kwargs['pk'])
        return (Appointment.objects
                .filter(doctor=doctor)
                .select_related('doctor__specialty', 'patient', 'review'))
