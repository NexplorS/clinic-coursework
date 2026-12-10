from django.db import models
from django.utils.translation import gettext_lazy as _


class Announcement(models.Model):
    """
    Доска объявлений клиники.
    Один и тот же раздел хранит три вида записей:
    обычные объявления, события и акции. Вид выбирается в поле kind.
    """
    KIND_NEWS = 'news'
    KIND_EVENT = 'event'
    KIND_PROMO = 'promo'
    # название вида переводится: «Акция» / «Aksiya» / «Promotion»
    KIND_CHOICES = [
        (KIND_NEWS, _('Объявление')),
        (KIND_EVENT, _('Событие')),
        (KIND_PROMO, _('Акция')),
    ]

    title = models.CharField(_('Заголовок'), max_length=150)
    text = models.TextField(_('Текст'))
    kind = models.CharField(_('Вид'), max_length=10, choices=KIND_CHOICES, default=KIND_NEWS)
    image = models.ImageField(_('Картинка'), upload_to='announcements/', blank=True, null=True)
    # для события - дата проведения, для акции - дата начала
    date = models.DateField(_('Дата события / начало акции'), null=True, blank=True)
    # только для акций
    end_date = models.DateField(_('Акция действует до'), null=True, blank=True)
    # снятое с публикации объявление видят только администраторы
    is_published = models.BooleanField(_('Опубликовано'), default=True)
    created_at = models.DateTimeField(_('Создано'), auto_now_add=True)

    class Meta:
        verbose_name = _('Объявление')
        verbose_name_plural = _('Доска объявлений')
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.get_kind_display()}] {self.title}'


class AlbumPhoto(models.Model):
    """Фотография в альбоме клиники."""
    title = models.CharField(_('Название'), max_length=150)
    description = models.TextField(_('Описание'), blank=True)
    image = models.ImageField(_('Фото'), upload_to='album/')
    created_at = models.DateTimeField(_('Добавлено'), auto_now_add=True)

    class Meta:
        verbose_name = _('Фото')
        verbose_name_plural = _('Альбом клиники')
        ordering = ['-created_at']

    def __str__(self):
        return self.title
