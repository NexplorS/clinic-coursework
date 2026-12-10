from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Appointment, Review


class ReviewInline(admin.StackedInline):
    """Оценка показывается прямо на странице записи."""
    model = Review
    extra = 0
    max_num = 1
    readonly_fields = ['created_at']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """Все записи на приём: фильтр по врачу и дате, поиск по пациенту."""
    list_display = ['date', 'time', 'doctor', 'patient_name', 'short_reason', 'rating']
    list_filter = ['doctor', 'doctor__specialty', 'date']
    search_fields = ['patient__last_name', 'patient__first_name', 'patient__username',
                     'doctor__last_name', 'reason']
    date_hierarchy = 'date'
    list_select_related = ['doctor', 'patient', 'review']
    inlines = [ReviewInline]

    @admin.display(description=_('Пациент'), ordering='patient__last_name')
    def patient_name(self, obj):
        return obj.patient.get_full_name() or obj.patient.username

    @admin.display(description=_('Причина'))
    def short_reason(self, obj):
        return obj.reason if len(obj.reason) <= 50 else obj.reason[:50] + '…'

    @admin.display(description=_('Оценка'))
    def rating(self, obj):
        review = getattr(obj, 'review', None)
        return f'{review.rating}/5' if review else '—'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Оценки, которые пациенты поставили врачам."""
    list_display = ['doctor', 'patient', 'appointment_date', 'rating', 'comment', 'created_at']
    list_filter = ['rating', 'appointment__doctor']
    search_fields = ['comment', 'appointment__doctor__last_name', 'appointment__patient__last_name']
    list_select_related = ['appointment__doctor', 'appointment__patient']
    readonly_fields = ['appointment', 'created_at']

    @admin.display(description=_('Врач'), ordering='appointment__doctor__last_name')
    def doctor(self, obj):
        return obj.appointment.doctor.full_name

    @admin.display(description=_('Пациент'))
    def patient(self, obj):
        return obj.appointment.patient.get_full_name() or obj.appointment.patient.username

    @admin.display(description=_('Дата приёма'), ordering='appointment__date')
    def appointment_date(self, obj):
        return obj.appointment.date
