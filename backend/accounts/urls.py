from django.urls import path
from rest_framework import routers
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import MeView, PatientViewSet, RegisterView

router = routers.SimpleRouter()
router.register(r'patients', PatientViewSet, basename='patient')

urlpatterns = [
    # Регистрация и авторизация (JWT)
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),    # получить access + refresh
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),         # обновить access
    path('auth/me/', MeView.as_view(), name='me'),                                   # личный кабинет
]

urlpatterns += router.urls
