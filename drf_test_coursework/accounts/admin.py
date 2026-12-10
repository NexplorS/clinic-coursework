from django.contrib import admin
from django.db.models import Count
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from django.utils.translation import gettext_lazy as _

from .models import PatientProfile


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    """Список пациентов клиники и история посещений каждого пациента."""
    list_display = ['patient_name', 'username', 'phone', 'birth_date', 'appointments_count', 'appointments_link']
    search_fields = ['user__last_name', 'user__first_name', 'user__username', 'phone']
    list_select_related = ['user']
    # пользователя менять нельзя, чтобы случайно не «пересадить» профиль на другой аккаунт
    readonly_fields = ['user', 'visit_history']
    fields = ['user', 'phone', 'birth_date', 'visit_history']

    def get_queryset(self, request):
        # сотрудники - не пациенты; заодно считаем количество записей одним запросом
        return (super().get_queryset(request)
                .filter(user__is_staff=False)
                .annotate(appointments_total=Count('user__appointments')))

    @admin.display(description=_('ФИО'), ordering='user__last_name')
    def patient_name(self, obj):
        return obj.full_name

    @admin.display(description=_('Логин'), ordering='user__username')
    def username(self, obj):
        return obj.user.username

    @admin.display(description=_('Записей'), ordering='appointments_total')
    def appointments_count(self, obj):
        return obj.appointments_total

    @admin.display(description=_('История'))
    def appointments_link(self, obj):
        # ссылка на список записей, уже отфильтрованный по этому пациенту
        url = reverse('admin:appointments_appointment_changelist') + f'?patient__id__exact={obj.user_id}'
        return format_html('<a href="{}">{}</a>', url, _('Открыть записи'))

    @admin.display(description=_('История посещений'))
    def visit_history(self, obj):
        """Таблица всех приёмов пациента прямо на странице пациента."""
        appointments = obj.user.appointments.select_related('doctor', 'review')
        if not appointments:
            return _('Записей пока нет')

        rows = format_html_join(
            '', '<tr><td>{} {}</td><td>{}</td><td>{}</td><td>{}</td></tr>',
            (
                (a.date.strftime('%d.%m.%Y'), a.time.strftime('%H:%M'), a.doctor.full_name, a.reason,
                 f'{a.review.rating}/5' if hasattr(a, 'review') else '—')
                for a in appointments
            ),
        )
        return format_html(
            '<table><thead><tr><th>{}</th><th>{}</th><th>{}</th><th>{}</th></tr></thead>'
            '<tbody>{}</tbody></table>',
            _('Дата'), _('Врач'), _('Причина'), _('Оценка'), rows,
        )
