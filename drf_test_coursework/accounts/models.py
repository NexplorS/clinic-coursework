from django.contrib.auth.models import User
from django.db import models
from django.utils.translation import gettext_lazy as _


class PatientProfile(models.Model):
    """
    Профиль пациента.
    Логин, пароль, имя, фамилию и e-mail хранит стандартная модель User,
    а здесь лежат дополнительные данные пациента.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile',
                                verbose_name=_('Пользователь'))
    phone = models.CharField(_('Телефон'), max_length=20, blank=True)
    birth_date = models.DateField(_('Дата рождения'), null=True, blank=True)

    class Meta:
        verbose_name = _('Пациент')
        verbose_name_plural = _('Пациенты')
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        # если имя не указано - показываем логин
        return self.user.get_full_name() or self.user.username
