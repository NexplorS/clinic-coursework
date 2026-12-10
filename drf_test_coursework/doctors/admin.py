from django.contrib import admin
from django.db.models import Avg, Count
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Doctor, Specialty


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ['name', 'doctors_count']
    search_fields = ['name']

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(doctors_total=Count('doctors'))

    @admin.display(description=_('Врачей'), ordering='doctors_total')
    def doctors_count(self, obj):
        return obj.doctors_total


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    """Список врачей: средняя оценка и ссылка на историю приёмов каждого врача."""
    list_display = ['full_name', 'specialty', 'experience', 'cabinet', 'work_hours',
                    'average_rating', 'is_active', 'appointments_link']
    list_filter = ['specialty', 'is_active']
    list_editable = ['is_active']
    search_fields = ['last_name', 'first_name', 'middle_name']
    list_select_related = ['specialty']
    readonly_fields = ['photo_preview']
    fieldsets = [
        (_('Врач'), {'fields': ['last_name', 'first_name', 'middle_name', 'specialty', 'experience',
                             'description', 'photo', 'photo_preview']}),
        (_('Приём'), {'fields': ['cabinet', 'work_start', 'work_end', 'is_active']}),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            rating=Avg('appointments__review__rating'),
            reviews_total=Count('appointments__review'),
        )

    @admin.display(description=_('ФИО'), ordering='last_name')
    def full_name(self, obj):
        return obj.full_name

    @admin.display(description=_('Часы приёма'))
    def work_hours(self, obj):
        return f'{obj.work_start:%H:%M}–{obj.work_end:%H:%M}'

    @admin.display(description=_('Оценка'), ordering='rating')
    def average_rating(self, obj):
        if obj.rating is None:
            return '—'
        return f'{obj.rating:.1f} ({obj.reviews_total})'

    @admin.display(description=_('История приёмов'))
    def appointments_link(self, obj):
        url = reverse('admin:appointments_appointment_changelist') + f'?doctor__id__exact={obj.id}'
        return format_html('<a href="{}">{}</a>', url, _('Открыть'))

    @admin.display(description=_('Превью'))
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="max-height: 150px; border-radius: 6px;">', obj.photo.url)
        return _('Фото не загружено')
