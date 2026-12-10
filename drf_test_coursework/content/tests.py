from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from core.testing import make_patient, make_staff
from .models import Announcement


class AnnouncementTests(APITestCase):
    """Доска объявлений: читать могут все, писать - только контент-менеджер."""

    @classmethod
    def setUpTestData(cls):
        call_command('create_roles', verbosity=0)
        Announcement.objects.create(title='День открытых дверей', text='...', kind='event')
        Announcement.objects.create(title='Скидка 20%', text='...', kind='promo')
        Announcement.objects.create(title='Черновик', text='...', kind='promo', is_published=False)
        cls.patient = make_patient('patient')
        cls.content_manager = make_staff('content', 'Контент-менеджер')
        cls.registrar = make_staff('registrar', 'Регистратура')

    def test_filter_by_kind(self):
        response = self.client.get('/api/v1/announcements/', {'kind': 'promo'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # черновик посетителям не показываем
        self.assertEqual([a['title'] for a in response.data['results']], ['Скидка 20%'])

    def test_who_can_create(self):
        data = {'title': 'Новая акция', 'text': 'Текст', 'kind': 'promo'}

        self.assertEqual(self.client.post('/api/v1/announcements/', data).status_code,
                         status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(self.patient)
        self.assertEqual(self.client.post('/api/v1/announcements/', data).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.registrar)
        self.assertEqual(self.client.post('/api/v1/announcements/', data).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.content_manager)
        self.assertEqual(self.client.post('/api/v1/announcements/', data).status_code, status.HTTP_201_CREATED)

    def test_content_manager_sees_drafts(self):
        self.client.force_authenticate(self.content_manager)
        response = self.client.get('/api/v1/announcements/', {'kind': 'promo'})
        self.assertEqual(response.data['count'], 2)
