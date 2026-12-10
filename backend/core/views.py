from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.reverse import reverse


@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    """
    Корень API: список основных адресов.
    Удобно открыть http://127.0.0.1:8000/api/ в браузере и пройтись по ссылкам.
    """
    def url(name):
        return reverse(name, request=request)

    return Response({
        'Регистрация': url('register'),
        'Вход (JWT)': url('token_obtain_pair'),
        'Обновить токен': url('token_refresh'),
        'Личный кабинет': url('me'),
        'Специальности': url('specialty-list'),
        'Врачи': url('doctor-list'),
        'Записи на приём': url('appointment-list'),
        'Предстоящие приёмы': url('appointment-upcoming'),
        'История посещений': url('appointment-history'),
        'Оценки': url('review-list'),
        'Пациенты (для админа)': url('patient-list'),
        'Доска объявлений': url('announcement-list'),
        'Альбом': url('album-list'),
    })
