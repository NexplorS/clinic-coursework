from datetime import time, timedelta

from django.core.management import call_command
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from core.testing import make_doctor, make_patient, make_staff, next_workday, previous_workday
from .models import Appointment, Review


class AppointmentTests(APITestCase):
    """Запись на приём, перенос, отмена, история и оценка."""

    @classmethod
    def setUpTestData(cls):
        call_command('create_roles', verbosity=0)
        cls.doctor = make_doctor()
        cls.patient = make_patient('patient')
        cls.other = make_patient('other')
        cls.registrar = make_staff('registrar', 'Регистратура')
        cls.day = next_workday()

    def setUp(self):
        self.client.force_authenticate(self.patient)

    def book(self, **data):
        payload = {'doctor': self.doctor.id, 'date': self.day.isoformat(), 'time': '10:00', 'reason': 'Осмотр'}
        payload.update(data)
        return self.client.post('/api/v1/appointments/', payload)

    # ---------- запись ----------

    def test_book_appointment(self):
        response = self.book()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # пациент берётся из токена, а не из запроса
        self.assertEqual(response.data['patient'], self.patient.id)
        self.assertEqual(response.data['time'], '10:00')

    def test_cannot_book_busy_time(self):
        self.book()
        self.client.force_authenticate(self.other)
        response = self.book()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('time', response.data)

    def test_cannot_book_in_past(self):
        response = self.book(date=(timezone.localdate() - timedelta(days=1)).isoformat())
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cannot_book_outside_working_hours(self):
        self.assertEqual(self.book(time='20:00').status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.book(time='10:15').status_code, status.HTTP_400_BAD_REQUEST)  # не по сетке 30 мин

    def test_cannot_book_on_day_off(self):
        sunday = self.day + timedelta(days=(6 - self.day.weekday()))
        self.assertEqual(self.book(date=sunday.isoformat()).status_code, status.HTTP_400_BAD_REQUEST)

    def test_reason_is_required(self):
        self.assertEqual(self.book(reason='   ').status_code, status.HTTP_400_BAD_REQUEST)

    # ---------- просмотр, перенос, отмена ----------

    def test_patient_sees_only_own_appointments(self):
        Appointment.objects.create(patient=self.other, doctor=self.doctor, date=self.day, time=time(11, 0),
                                   reason='Чужая запись')
        self.book()
        response = self.client.get('/api/v1/appointments/')
        self.assertEqual(response.data['count'], 1)

    def test_patch_moves_appointment(self):
        appointment_id = self.book().data['id']
        response = self.client.patch(f'/api/v1/appointments/{appointment_id}/', {'time': '12:30'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['time'], '12:30')

    def test_patient_can_cancel_future_appointment(self):
        appointment_id = self.book().data['id']
        response = self.client.delete(f'/api/v1/appointments/{appointment_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_patient_cannot_delete_foreign_appointment(self):
        foreign = Appointment.objects.create(patient=self.other, doctor=self.doctor, date=self.day,
                                             time=time(11, 0), reason='Чужая')
        response = self.client.delete(f'/api/v1/appointments/{foreign.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)  # чужие записи не видны вообще

    def test_registrar_can_delete_any_appointment(self):
        appointment_id = self.book().data['id']
        self.client.force_authenticate(self.registrar)
        response = self.client.delete(f'/api/v1/appointments/{appointment_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    # ---------- история и оценка ----------

    def make_past_appointment(self):
        return Appointment.objects.create(patient=self.patient, doctor=self.doctor, date=previous_workday(),
                                          time=time(9, 0), reason='Было вчера')

    def test_history_and_upcoming(self):
        past = self.make_past_appointment()
        future_id = self.book().data['id']

        history = self.client.get('/api/v1/appointments/history/').data['results']
        upcoming = self.client.get('/api/v1/appointments/upcoming/').data['results']
        self.assertEqual([a['id'] for a in history], [past.id])
        self.assertEqual([a['id'] for a in upcoming], [future_id])

    def test_cannot_cancel_past_appointment(self):
        past = self.make_past_appointment()
        response = self.client.delete(f'/api/v1/appointments/{past.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_rate_past_appointment_once(self):
        past = self.make_past_appointment()
        url = f'/api/v1/appointments/{past.id}/review/'

        response = self.client.post(url, {'rating': 5, 'comment': 'Спасибо!'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Review.objects.get(appointment=past).rating, 5)

        # второй раз нельзя
        self.assertEqual(self.client.post(url, {'rating': 4}).status_code, status.HTTP_400_BAD_REQUEST)

        # средняя оценка появилась у врача
        doctor = self.client.get(f'/api/v1/doctors/{self.doctor.id}/').data
        self.assertEqual(doctor['rating'], 5.0)

    def test_cannot_rate_future_appointment(self):
        appointment_id = self.book().data['id']
        response = self.client.post(f'/api/v1/appointments/{appointment_id}/review/', {'rating': 5})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_rating_must_be_from_1_to_5(self):
        past = self.make_past_appointment()
        response = self.client.post(f'/api/v1/appointments/{past.id}/review/', {'rating': 7})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
