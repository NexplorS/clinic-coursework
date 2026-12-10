from datetime import time

from django.db import models


class Specialty(models.Model):
    """Специальность врача: терапевт, стоматолог, кардиолог и т.д."""
    name = models.CharField('Название', max_length=100, unique=True)
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Специальность'
        verbose_name_plural = 'Специальности'
        ordering = ['name']

    def __str__(self):
        return self.name


class Doctor(models.Model):
    """Врач клиники."""
    last_name = models.CharField('Фамилия', max_length=50)
    first_name = models.CharField('Имя', max_length=50)
    middle_name = models.CharField('Отчество', max_length=50, blank=True)
    # PROTECT - нельзя удалить специальность, пока к ней привязаны врачи
    specialty = models.ForeignKey(Specialty, on_delete=models.PROTECT, related_name='doctors',
                                  verbose_name='Специальность')
    experience = models.PositiveSmallIntegerField('Стаж (лет)', default=0)
    cabinet = models.CharField('Кабинет', max_length=10, blank=True)
    description = models.TextField('О враче', blank=True)
    photo = models.ImageField('Фото', upload_to='doctors/', blank=True, null=True)

    # Рабочие часы - из них считаются свободные слоты для записи
    work_start = models.TimeField('Начало приёма', default=time(9, 0))
    work_end = models.TimeField('Конец приёма', default=time(18, 0))

    # Если врач уволился или в отпуске - снимаем галочку, записаться к нему нельзя,
    # но история его приёмов остаётся в базе
    is_active = models.BooleanField('Ведёт приём', default=True)

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.full_name} ({self.specialty})'

    @property
    def full_name(self):
        return ' '.join(part for part in [self.last_name, self.first_name, self.middle_name] if part)
