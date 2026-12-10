"""
Фильтры для записей на приём (django-filter).

Если написать просто filterset_fields = ['patient'], то в браузерной версии API
появится выпадающий список со ВСЕМИ пользователями базы - его увидел бы любой пациент.
Поэтому фильтруем по числовому id: ?patient=5, ?doctor=1, ?date=2026-12-15
"""
import django_filters
from django.utils.translation import gettext_lazy as _

from .models import Appointment


class AppointmentFilter(django_filters.FilterSet):
    doctor = django_filters.NumberFilter(field_name='doctor_id', label=_('Врач (id)'))
    patient = django_filters.NumberFilter(field_name='patient_id', label=_('Пациент (id)'))
    date = django_filters.DateFilter(label=_('Дата приёма'))

    class Meta:
        model = Appointment
        fields = ['doctor', 'patient', 'date']
