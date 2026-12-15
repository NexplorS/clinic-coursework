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
