"""Небольшие помощники для автотестов (используются в tests.py разных приложений)."""
from datetime import time, timedelta

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.utils import timezone

from accounts.models import PatientProfile
from doctors.models import Doctor, Specialty

PASSWORD = 'TestPass12345'


def make_patient(username):
    user = User.objects.create_user(username=username, password=PASSWORD, first_name=username.title())
    PatientProfile.objects.create(user=user)
    return user


def make_staff(username, group_name):
    """Сотрудник из группы, созданной командой create_roles."""
    user = User.objects.create_user(username=username, password=PASSWORD, is_staff=True)
    user.groups.add(Group.objects.get(name=group_name))
    return user


def make_doctor(**kwargs):
    specialty, _ = Specialty.objects.get_or_create(name='Терапевт')
    data = {'last_name': 'Орлова', 'first_name': 'Наталья', 'specialty': specialty,
            'work_start': time(9, 0), 'work_end': time(18, 0)}
    data.update(kwargs)
    return Doctor.objects.create(**data)


def next_workday(days_from_today=1):
    """Ближайший рабочий день, начиная с завтрашнего."""
    day = timezone.localdate() + timedelta(days=days_from_today)
    while day.weekday() not in settings.CLINIC_WORKING_DAYS:
        day += timedelta(days=1)
    return day


def previous_workday():
    day = timezone.localdate() - timedelta(days=1)
    while day.weekday() not in settings.CLINIC_WORKING_DAYS:
        day -= timedelta(days=1)
    return day
