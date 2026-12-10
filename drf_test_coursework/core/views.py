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
                'register': link('register'),
                'login': link('token_obtain_pair'),
                'refresh': link('token_refresh'),
                'me': link('me'),
            },
            'specialties': link('specialty-list'),
            'doctors': link('doctor-list'),
            'appointments': link('appointment-list'),
            'reviews': link('review-list'),
            'patients': link('patient-list'),
            'announcements': link('announcement-list'),
            'album': link('album-list'),
        })
