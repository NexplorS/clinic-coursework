from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import AlbumPhoto, Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    """Доска объявлений: объявления, события и акции."""
    list_display = ['title', 'kind', 'date', 'end_date', 'is_published', 'created_at']
    list_filter = ['kind', 'is_published']
    list_editable = ['is_published']
    search_fields = ['title', 'text']


@admin.register(AlbumPhoto)
class AlbumPhotoAdmin(admin.ModelAdmin):
    """Альбом клиники с маленьким превью фото в списке."""
    list_display = ['preview', 'title', 'created_at']
    list_display_links = ['preview', 'title']
    search_fields = ['title', 'description']
    readonly_fields = ['preview']

    @admin.display(description=_('Фото'))
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height: 60px; border-radius: 4px;">', obj.image.url)
        return '—'
