from rest_framework import routers

from .views import AppointmentViewSet, ReviewViewSet

router = routers.SimpleRouter()
router.register(r'appointments', AppointmentViewSet, basename='appointment')
router.register(r'reviews', ReviewViewSet, basename='review')

urlpatterns = router.urls
