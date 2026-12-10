from rest_framework import routers

from .views import AlbumPhotoViewSet, AnnouncementViewSet

router = routers.SimpleRouter()
router.register(r'announcements', AnnouncementViewSet, basename='announcement')
router.register(r'album', AlbumPhotoViewSet, basename='album')

urlpatterns = router.urls
