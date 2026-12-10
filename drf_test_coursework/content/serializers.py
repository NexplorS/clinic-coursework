from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import AlbumPhoto, Announcement


class AnnouncementSerializer(serializers.ModelSerializer):
    # название вида на языке запроса: «Акция» / «Aksiya» / «Promotion»
    kind_display = serializers.CharField(source='get_kind_display', read_only=True)

    class Meta:
        model = Announcement
        fields = ['id', 'title', 'text', 'kind', 'kind_display', 'image',
                  'date', 'end_date', 'is_published', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate(self, attrs):
        start = attrs.get('date', getattr(self.instance, 'date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError({'end_date': _('Дата окончания не может быть раньше даты начала.')})
        return attrs


class AlbumPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlbumPhoto
        fields = ['id', 'title', 'description', 'image', 'created_at']
        read_only_fields = ['id', 'created_at']
