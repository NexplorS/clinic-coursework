from datetime import datetime

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    """Запись пациента на приём к врачу."""
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments',
                                verbose_name='Пациент')
    # PROTECT - врача с историей приёмов нельзя удалить (можно только сделать неактивным)
    doctor = models.ForeignKey('doctors.Doctor', on_delete=models.PROTECT, related_name='appointments',
                               verbose_name='Врач')
    date = models.DateField('Дата приёма')
    time = models.TimeField('Время приёма')
    reason = models.TextField('Причина посещения', max_length=500)
    created_at = models.DateTimeField('Создана', auto_now_add=True)

    class Meta:
        verbose_name = 'Запись на приём'
        verbose_name_plural = 'Записи на приём'
        ordering = ['-date', '-time']
        # к одному врачу на одно и то же время может быть только одна запись
        constraints = [
            models.UniqueConstraint(fields=['doctor', 'date', 'time'], name='unique_doctor_date_time'),
        ]

    def __str__(self):
        return f'{self.date} {self.time:%H:%M} - {self.doctor.full_name} - {self.patient.username}'

    @property
    def owner(self):
        """Владелец записи (нужно для permission IsOwnerOrStaff)."""
        return self.patient

    @property
    def start_datetime(self):
        """Дата и время приёма с учётом часового пояса клиники."""
        return timezone.make_aware(datetime.combine(self.date, self.time))

    @property
    def is_past(self):
        """True, если время приёма уже прошло - запись попадает в историю посещений."""
        return self.start_datetime <= timezone.now()


class Review(models.Model):
    """Оценка (отзыв) пациента за прошедший приём."""
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='review',
                                       verbose_name='Запись')
    rating = models.PositiveSmallIntegerField(
        'Оценка',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Дата отзыва', auto_now_add=True)

    class Meta:
        verbose_name = 'Оценка за приём'
        verbose_name_plural = 'Оценки за приём'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.rating}/5 - {self.appointment.doctor.full_name}'

    @property
    def owner(self):
        """Отзыв принадлежит пациенту, который был на приёме."""
        return self.appointment.patient
