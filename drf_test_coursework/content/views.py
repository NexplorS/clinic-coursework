from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissionsOrAnonReadOnly

from core.paginators import AlbumPagination
from core.permissions import user_can
from .models import AlbumPhoto, Announcement
from .serializers import AlbumPhotoSerializer, AnnouncementSerializer


# ---------------------------------------- ДОСКА ОБЪЯВЛЕНИЙ ----------------------------------------

class AnnouncementViewSet(viewsets.ModelViewSet):
    """
    Доска объявлений: объявления, события и акции клиники.
    GET /api/v1/announcements/              - всё подряд
    GET /api/v1/announcements/?kind=event   - события
    GET /api/v1/announcements/?kind=promo   - акции
    GET /api/v1/announcements/?kind=news    - объявления
    GET /api/v1/announcements/?search=      - поиск по заголовку и тексту
    POST / PUT / PATCH / DELETE             - контент-менеджер (права на модель Announcement)
    """
    serializer_class = AnnouncementSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    filterset_fields = ['kind', 'is_published']
    search_fields = ['title', 'text']
    ordering_fields = ['created_at', 'date']

    def get_queryset(self):
        queryset = Announcement.objects.all()

        # черновики (не опубликованные) видят только те, кто может их редактировать
        if not user_can(self.request.user, 'content.change_announcement'):
            queryset = queryset.filter(is_published=True)
        return queryset


# ---------------------------------------- АЛЬБОМ КЛИНИКИ ----------------------------------------

class AlbumPhotoViewSet(viewsets.ModelViewSet):
    """
    Альбом клиники.
    GET /api/v1/album/              - фотографии (по 9 на страницу)
    POST / PUT / PATCH / DELETE     - контент-менеджер (картинку отправлять как multipart/form-data)
    """
    queryset = AlbumPhoto.objects.all()
    serializer_class = AlbumPhotoSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = AlbumPagination
    search_fields = ['title', 'description']
