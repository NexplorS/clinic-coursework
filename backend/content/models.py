from django.db import models


class Announcement(models.Model):
    """
    Доска объявлений клиники.
    Один и тот же раздел хранит три вида записей:
    обычные объявления, события и акции. Вид выбирается в поле kind.
    """
    KIND_NEWS = 'news'
    KIND_EVENT = 'event'
    KIND_PROMO = 'promo'
    KIND_CHOICES = [
        (KIND_NEWS, 'Объявление'),
        (KIND_EVENT, 'Событие'),
        (KIND_PROMO, 'Акция'),
    ]

    title = models.CharField('Заголовок', max_length=150)
    text = models.TextField('Текст')
    kind = models.CharField('Вид', max_length=10, choices=KIND_CHOICES, default=KIND_NEWS)
    image = models.ImageField('Картинка', upload_to='announcements/', blank=True, null=True)
    # для события - дата проведения, для акции - дата начала
    date = models.DateField('Дата события / начало акции', null=True, blank=True)
    # только для акций
    end_date = models.DateField('Акция действует до', null=True, blank=True)
    # снятое с публикации объявление видят только администраторы
    is_published = models.BooleanField('Опубликовано', default=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Объявление'
        verbose_name_plural = 'Доска объявлений'
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.get_kind_display()}] {self.title}'


class AlbumPhoto(models.Model):
    """Фотография в альбоме клиники."""
    title = models.CharField('Название', max_length=150)
    description = models.TextField('Описание', blank=True)
    image = models.ImageField('Фото', upload_to='album/')
    created_at = models.DateTimeField('Добавлено', auto_now_add=True)

    class Meta:
        verbose_name = 'Фото'
        verbose_name_plural = 'Альбом клиники'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
