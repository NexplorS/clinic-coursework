from datetime import time

from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from appointments.models import Appointment
from core.testing import make_doctor, make_patient, make_staff, next_workday
from .models import Specialty


class DoctorApiTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        call_command('create_roles', verbosity=0)
        cls.doctor = make_doctor()
        cls.inactive = make_doctor(last_name='Уволенный', is_active=False)
        cls.patient = make_patient('patient')
        cls.manager = make_staff('manager', 'Старший администратор')
        cls.registrar = make_staff('registrar', 'Регистратура')

    def test_anyone_can_see_active_doctors(self):
        response = self.client.get('/api/v1/doctors/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [d['last_name'] for d in response.data['results']]
        self.assertEqual(names, ['Орлова'])  # неактивного врача пациенты не видят
        self.assertIn('total_pages', response.data)  # наша пагинация

    def test_filters_search_and_ordering(self):
        """Фильтры из settings.DEFAULT_FILTER_BACKENDS: ?specialty=  ?search=  ?ordering="""
        cardiology = Specialty.objects.create(name='Кардиолог')
        make_doctor(last_name='Ахмедов', specialty=cardiology, experience=20)

        response = self.client.get('/api/v1/doctors/', {'specialty': cardiology.id})
        self.assertEqual([d['last_name'] for d in response.data['results']], ['Ахмедов'])

        response = self.client.get('/api/v1/doctors/', {'search': 'кардио'})
        self.assertEqual([d['last_name'] for d in response.data['results']], ['Ахмедов'])

        response = self.client.get('/api/v1/doctors/', {'ordering': '-experience'})
        self.assertEqual([d['last_name'] for d in response.data['results']], ['Ахмедов', 'Орлова'])

    def test_only_manager_can_add_doctor(self):
        specialty = Specialty.objects.first()
        data = {'last_name': 'Новый', 'first_name': 'Врач', 'specialty': specialty.id,
                'work_start': '09:00', 'work_end': '15:00'}

        self.assertEqual(self.client.post('/api/v1/doctors/', data).status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(self.patient)
        self.assertEqual(self.client.post('/api/v1/doctors/', data).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.manager)
        self.assertEqual(self.client.post('/api/v1/doctors/', data).status_code, status.HTTP_201_CREATED)

    def test_free_slots_exclude_busy_time(self):
        day = next_workday()
        Appointment.objects.create(patient=self.patient, doctor=self.doctor, date=day, time=time(9, 0),
                                   reason='Осмотр')

        response = self.client.get(f'/api/v1/doctors/{self.doctor.id}/free-slots/', {'date': day.isoformat()})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn('09:00', response.data['slots'])   # занято
        self.assertIn('09:30', response.data['slots'])      # свободно
        self.assertEqual(response.data['slots'][-1], '17:30')  # последний приём до 18:00

    def test_doctor_history_only_for_staff(self):
        url = f'/api/v1/doctors/{self.doctor.id}/appointments/'

        self.client.force_authenticate(self.patient)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.registrar)
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)
