from rest_framework import generics
from rest_framework.permissions import DjangoModelPermissionsOrAnonReadOnly

from core.paginators import AlbumPagination
from core.permissions import user_can
from .models import AlbumPhoto, Announcement
from .serializers import AlbumPhotoSerializer, AnnouncementSerializer


# ---------------------------------------- ДОСКА ОБЪЯВЛЕНИЙ ----------------------------------------

def get_announcements(user):
    """Черновики (не опубликованные) видят только те, кто может их редактировать."""
    queryset = Announcement.objects.all()
    if not user_can(user, 'content.change_announcement'):
        queryset = queryset.filter(is_published=True)
    return queryset


class AnnouncementListView(generics.ListCreateAPIView):
    """
    Доска объявлений: объявления, события и акции клиники.
    GET  /api/v1/announcements/              - всё подряд
    GET  /api/v1/announcements/?kind=event   - события
    GET  /api/v1/announcements/?kind=promo   - акции
    GET  /api/v1/announcements/?kind=news    - объявления
    GET  /api/v1/announcements/?search=      - поиск по заголовку и тексту
    POST /api/v1/announcements/              - контент-менеджер (права на модель Announcement)
    """
    serializer_class = AnnouncementSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    filterset_fields = ['kind', 'is_published']
    search_fields = ['title', 'text']
    ordering_fields = ['created_at', 'date']

    def get_queryset(self):
        return get_announcements(self.request.user)


class AnnouncementDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET / PUT / PATCH / DELETE /api/v1/announcements/{id}/ - одно объявление."""
    serializer_class = AnnouncementSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]

    def get_queryset(self):
        return get_announcements(self.request.user)


# ---------------------------------------- АЛЬБОМ КЛИНИКИ ----------------------------------------

class AlbumListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/album/ - фотографии (по 9 на страницу)
    POST /api/v1/album/ - контент-менеджер (картинку отправлять как multipart/form-data)
    """
    queryset = AlbumPhoto.objects.all()
    serializer_class = AlbumPhotoSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = AlbumPagination
    search_fields = ['title', 'description']


class AlbumDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET / PUT / PATCH / DELETE /api/v1/album/{id}/ - одна фотография."""
    queryset = AlbumPhoto.objects.all()
    serializer_class = AlbumPhotoSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
