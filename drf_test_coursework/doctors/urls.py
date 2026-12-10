from rest_framework import routers

from .views import DoctorViewSet, SpecialtyViewSet

router = routers.SimpleRouter()
router.register(r'specialties', SpecialtyViewSet, basename='specialty')
router.register(r'doctors', DoctorViewSet, basename='doctor')

urlpatterns = router.urls
