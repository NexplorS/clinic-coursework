from datetime import time

from django.db import models
from django.utils.translation import gettext_lazy as _


class Specialty(models.Model):
    """Специальность врача: терапевт, стоматолог, кардиолог и т.д."""
    name = models.CharField(_('Название'), max_length=100, unique=True)
    description = models.TextField(_('Описание'), blank=True)

    class Meta:
        verbose_name = _('Специальность')
        verbose_name_plural = _('Специальности')
        ordering = ['name']

    def __str__(self):
        return self.name


class Doctor(models.Model):
    """Врач клиники."""
    last_name = models.CharField(_('Фамилия'), max_length=50)
    first_name = models.CharField(_('Имя'), max_length=50)
    middle_name = models.CharField(_('Отчество'), max_length=50, blank=True)
    # PROTECT - нельзя удалить специальность, пока к ней привязаны врачи
    specialty = models.ForeignKey(Specialty, on_delete=models.PROTECT, related_name='doctors',
                                  verbose_name=_('Специальность'))
    experience = models.PositiveSmallIntegerField(_('Стаж (лет)'), default=0)
    cabinet = models.CharField(_('Кабинет'), max_length=10, blank=True)
    description = models.TextField(_('О враче'), blank=True)
    photo = models.ImageField(_('Фото'), upload_to='doctors/', blank=True, null=True)

    # Рабочие часы - из них считаются свободные слоты для записи
    work_start = models.TimeField(_('Начало приёма'), default=time(9, 0))
    work_end = models.TimeField(_('Конец приёма'), default=time(18, 0))

    # Если врач уволился или в отпуске - снимаем галочку, записаться к нему нельзя,
    # но история его приёмов остаётся в базе
    is_active = models.BooleanField(_('Ведёт приём'), default=True)

    class Meta:
        verbose_name = _('Врач')
        verbose_name_plural = _('Врачи')
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.full_name} ({self.specialty})'

    @property
    def full_name(self):
        return ' '.join(part for part in [self.last_name, self.first_name, self.middle_name] if part)
