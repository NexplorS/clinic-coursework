from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from core.testing import make_patient, make_staff


class AuthTests(APITestCase):
    """Регистрация, вход по JWT и личный кабинет."""

    def test_register_login_and_profile(self):
        # 1. регистрация
        response = self.client.post('/api/v1/auth/register/', {
            'username': 'newpatient', 'password': 'StrongPass123', 'password2': 'StrongPass123',
            'first_name': 'Анна', 'last_name': 'Смирнова', 'email': 'anna@mail.local', 'phone': '+7 700 000 00 00',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn('password', response.data)  # пароль не должен возвращаться

        # 2. вход - получаем JWT-токены
        response = self.client.post('/api/v1/auth/login/', {'username': 'newpatient', 'password': 'StrongPass123'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

        # 3. личный кабинет с токеном
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {response.data["access"]}')
        response = self.client.get('/api/v1/auth/me/')
        self.assertEqual(response.data['phone'], '+7 700 000 00 00')

        # 4. PATCH - меняем только телефон
        response = self.client.patch('/api/v1/auth/me/', {'phone': '+7 777 777 77 77'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['phone'], '+7 777 777 77 77')
        self.assertEqual(response.data['first_name'], 'Анна')

    def test_register_passwords_must_match(self):
        response = self.client.post('/api/v1/auth/register/', {
            'username': 'user2', 'password': 'StrongPass123', 'password2': 'OtherPass123',
            'first_name': 'Иван', 'last_name': 'Иванов',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password2', response.data)

    def test_me_requires_token(self):
        response = self.client.get('/api/v1/auth/me/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class PatientListTests(APITestCase):
    """Список пациентов видит только персонал с нужным правом."""

    @classmethod
    def setUpTestData(cls):
        call_command('create_roles', verbosity=0)
        cls.patient = make_patient('patient')
        cls.registrar = make_staff('registrar', 'Регистратура')
        cls.content_manager = make_staff('content', 'Контент-менеджер')

    def test_patient_cannot_see_patients(self):
        self.client.force_authenticate(self.patient)
        self.assertEqual(self.client.get('/api/v1/patients/').status_code, status.HTTP_403_FORBIDDEN)

    def test_content_manager_cannot_see_patients(self):
        self.client.force_authenticate(self.content_manager)
        self.assertEqual(self.client.get('/api/v1/patients/').status_code, status.HTTP_403_FORBIDDEN)

    def test_registrar_sees_patients(self):
        self.client.force_authenticate(self.registrar)
        response = self.client.get('/api/v1/patients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # в списке только пациенты, сотрудников нет
        self.assertEqual([p['username'] for p in response.data['results']], ['patient'])
