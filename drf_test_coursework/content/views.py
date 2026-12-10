from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissionsOrAnonReadOnly

from core.paginators import AlbumPagination
from core.permissions import user_can
from .models import AlbumPhoto, Announcement
from .serializers import AlbumPhotoSerializer, AnnouncementSerializer


class AnnouncementViewSet(viewsets.ModelViewSet):
    """
    Доска объявлений: объявления, события и акции клиники.
    GET /api/announcements/              - всё подряд
    GET /api/announcements/?kind=event   - события
    GET /api/announcements/?kind=promo   - акции
    GET /api/announcements/?kind=news    - объявления
    POST / PUT / PATCH / DELETE          - контент-менеджер (права на модель Announcement)
    """
    serializer_class = AnnouncementSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]

    def get_queryset(self):
        queryset = Announcement.objects.all()

        # черновики (не опубликованные) видят только те, кто может их редактировать
        if not user_can(self.request.user, 'content.change_announcement'):
            queryset = queryset.filter(is_published=True)

        kind = self.request.query_params.get('kind')
        if kind:
            queryset = queryset.filter(kind=kind)
        return queryset


class AlbumPhotoViewSet(viewsets.ModelViewSet):
    """
    Альбом клиники.
    GET /api/album/              - фотографии (по 9 на страницу)
    POST / PUT / PATCH / DELETE  - контент-менеджер (картинку отправлять как multipart/form-data)
    """
    queryset = AlbumPhoto.objects.all()
    serializer_class = AlbumPhotoSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = AlbumPagination
