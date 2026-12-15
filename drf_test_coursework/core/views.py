from django.conf import settings
from django.contrib import admin
from django.shortcuts import render
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView


class ApiRootView(APIView):
    """
    GET /api/v1/ - стартовая страница API: ссылки на все разделы.
    Язык ответа выбирается заголовком Accept-Language: ru, uz или en.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        def link(name):
            return reverse(name, request=request)

        return Response({
            'message': _('API клиники «Здоровье»'),
            'language': get_language(),
            'auth': {
                'register': link('api_register'),
                'login': link('token_obtain_pair'),
                'refresh': link('token_refresh'),
                'me': link('api_me'),
            },
            'specialties': link('api_specialties'),
            'doctors': link('api_doctors'),
            'appointments': link('api_appointments'),
            'reviews': link('api_reviews'),
            'patients': link('api_patients'),
            'announcements': link('api_announcements'),
            'album': link('api_album'),
        })


def admin_lockout(request, response, credentials):
    """
    Страница «Вход временно заблокирован» (django-axes, настройка AXES_LOCKOUT_CALLABLE).
    Axes вызывает её, когда с одного IP-адреса ввели неверный пароль в админку
    AXES_FAILURE_LIMIT раз подряд. Страница в оформлении админки, код ответа 429.
    """
    context = {
        **admin.site.each_context(request),   # шапка админки: название, выбор языка
        'title': _('Вход временно заблокирован'),
        'failure_limit': settings.AXES_FAILURE_LIMIT,
        'cooloff_hours': settings.AXES_COOLOFF_TIME,
    }
    return render(request, 'admin/lockout.html', context, status=429)


def not_found(request, *args, **kwargs):
    """
    Обычная страница 404 (templates/404.html).
    На неё ведёт старый адрес /admin/ - админка спрятана по секретному адресу SECRET_ADMIN_URL.
    """
    return render(request, '404.html', status=404)
