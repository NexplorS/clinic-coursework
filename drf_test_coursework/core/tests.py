"""
Тесты мультиязычности.
Клиент отправляет заголовок Accept-Language (ru / uz / en),
и API отвечает на этом языке: и наши сообщения, и сообщения DRF.

И тесты защиты админ-панели: django-axes и спрятанный адрес.
"""
from datetime import timedelta
from unittest import skipIf

from axes.utils import reset
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from content.models import Announcement
from .testing import PASSWORD, make_doctor, make_patient


class LanguageTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        call_command('create_roles', verbosity=0)
        cls.doctor = make_doctor()
        cls.patient = make_patient('patient')
        Announcement.objects.create(title='Скидка', text='...', kind='promo')

    def book_yesterday(self, language):
        """Попытка записаться на вчера - сервер должен вернуть ошибку на нужном языке."""
        self.client.force_authenticate(self.patient)
        yesterday = timezone.localdate() - timedelta(days=1)
        data = {'doctor': self.doctor.id, 'date': yesterday.isoformat(), 'time': '10:00', 'reason': 'Осмотр'}
        response = self.client.post('/api/v1/appointments/', data, HTTP_ACCEPT_LANGUAGE=language)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        return response.data['date'][0]

    def test_our_messages_are_translated(self):
        self.assertEqual(self.book_yesterday('ru'), 'Нельзя записаться на прошедшую дату.')
        self.assertEqual(self.book_yesterday('uz'), 'Oʻtgan sanaga yozilib boʻlmaydi.')
        self.assertEqual(self.book_yesterday('en'), 'You cannot book a past date.')

    def test_drf_messages_are_translated(self):
        # у DRF нет узбекского перевода - он лежит в нашем locale/uz
        response = self.client.get('/api/v1/auth/me/', HTTP_ACCEPT_LANGUAGE='uz')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data['detail'], 'Avtorizatsiya maʼlumotlari berilmagan. Tizimga kiring.')

    def test_choices_are_translated(self):
        for language, expected in [('ru', 'Акция'), ('uz', 'Aksiya'), ('en', 'Promotion')]:
            response = self.client.get('/api/v1/announcements/', HTTP_ACCEPT_LANGUAGE=language)
            self.assertEqual(response.data['results'][0]['kind_display'], expected)
            self.assertEqual(response['Content-Language'], language)

    def test_unknown_language_falls_back_to_russian(self):
        response = self.client.get('/api/v1/', HTTP_ACCEPT_LANGUAGE='de')
        self.assertEqual(response.data['language'], 'ru')

    def test_admin_has_language_in_url(self):
        response = self.client.get(f'/uz/{settings.ADMIN_URL}/login/')
        self.assertContains(response, '«Salomatlik» klinikasi')
        # строки самой админки Django, которых нет в её узбекском переводе, - из нашего locale/uz
        self.assertContains(response, 'Foydalanuvchi nomi')
        self.assertContains(response, 'Mavzuni almashtirish')

        # адрес без языка перекидывает на адрес с языком
        response = self.client.get(f'/{settings.ADMIN_URL}/', HTTP_ACCEPT_LANGUAGE='en')
        self.assertRedirects(response, f'/en/{settings.ADMIN_URL}/', fetch_redirect_response=False)


class ApiRootTests(APITestCase):

    def test_root_lists_all_sections(self):
        response = self.client.get('/api/v1/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for section in ['doctors', 'appointments', 'announcements', 'album', 'patients']:
            self.assertIn(section, response.data)


class AdminProtectionTests(APITestCase):
    """django-axes: блокировка после неверных паролей в админку; старый адрес /admin/ - 404."""

    def setUp(self):
        User.objects.create_superuser('boss', password=PASSWORD)
        self.login_url = f'/ru/{settings.ADMIN_URL}/login/'

    def admin_login(self, password):
        return self.client.post(self.login_url, {'username': 'boss', 'password': password})

    def test_admin_login_works(self):
        self.assertEqual(self.admin_login(PASSWORD).status_code, status.HTTP_302_FOUND)

    def test_lockout_after_wrong_passwords(self):
        for _ in range(settings.AXES_FAILURE_LIMIT - 1):
            self.assertEqual(self.admin_login('wrong').status_code, status.HTTP_200_OK)   # форма с ошибкой
        # 5-я ошибка подряд - вход закрыт, даже с правильным паролем
        self.assertEqual(self.admin_login('wrong').status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        response = self.admin_login(PASSWORD)
        self.assertContains(response, 'Вход временно заблокирован', status_code=status.HTTP_429_TOO_MANY_REQUESTS)

        reset()   # снять блокировку - то же, что команда python manage.py axes_reset
        self.assertEqual(self.admin_login(PASSWORD).status_code, status.HTTP_302_FOUND)

    def test_site_login_is_not_locked(self):
        make_patient('anna')
        for _ in range(settings.AXES_FAILURE_LIMIT + 1):
            response = self.client.post('/api/v1/auth/login/', {'username': 'anna', 'password': 'wrong'})
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response = self.client.post('/api/v1/auth/login/', {'username': 'anna', 'password': PASSWORD})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @skipIf(settings.ADMIN_URL == 'admin', 'в .env не задан секретный SECRET_ADMIN_URL')
    def test_old_admin_address_is_not_found(self):
        for url in ['/admin/', '/ru/admin/', '/en/admin/login/']:
            with self.subTest(url=url):
                response = self.client.get(url, follow=True)   # /admin/ сначала перекидывает на /ru/admin/
                self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
                self.assertNotContains(response, settings.ADMIN_URL, status_code=status.HTTP_404_NOT_FOUND)
