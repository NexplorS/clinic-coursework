"""
Расчёт времени для записи на приём.

Рабочий день врача (work_start - work_end) делится на слоты
по APPOINTMENT_SLOT_MINUTES минут. Пациент может выбрать только
свободный слот, который ещё не прошёл.
"""
from datetime import datetime, timedelta

from django.conf import settings
from django.utils import timezone

from .models import Appointment


def get_day_slots(doctor, day):
    """Все слоты врача на день (без учёта занятых). В выходной - пустой список."""
    if day.weekday() not in settings.CLINIC_WORKING_DAYS:
        return []

    step = timedelta(minutes=settings.APPOINTMENT_SLOT_MINUTES)
    current = datetime.combine(day, doctor.work_start)
    end = datetime.combine(day, doctor.work_end)

    slots = []
    # последний приём должен закончиться не позже конца рабочего дня
    while current + step <= end:
        slots.append(current.time())
        current += step
    return slots


def get_busy_times(doctor, day, exclude_id=None):
    """Время, на которое к врачу уже кто-то записан.
    exclude_id - id записи, которую сейчас редактируют (её время не считаем занятым)."""
    appointments = Appointment.objects.filter(doctor=doctor, date=day)
    if exclude_id:
        appointments = appointments.exclude(id=exclude_id)
    return set(appointments.values_list('time', flat=True))


def get_free_slots(doctor, day, exclude_id=None):
    """Свободные слоты врача на день: не заняты и ещё не прошли."""
    busy = get_busy_times(doctor, day, exclude_id)
    now = timezone.localtime()

    free = []
    for slot in get_day_slots(doctor, day):
        if slot in busy:
            continue
        # сегодня показываем только то время, которое ещё не наступило
        if day == now.date() and slot <= now.time():
            continue
        free.append(slot)
    return free
