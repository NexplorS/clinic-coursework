"""
Страницы сайта клиники.

Django отдаёт только HTML-шаблон страницы (папка client/templates).
Данные (врачи, записи, объявления) страница загружает сама из API /api/v1/ через fetch,
а вход пациента проверяет JavaScript по JWT-токену.
Маршруты страниц (path) - в clinic/urls.py, рядом с адресами API.
"""
from django.shortcuts import render


def home(request):
    return render(request, 'index.html')


def doctors(request):
    return render(request, 'doctors.html')


def booking(request):
    return render(request, 'booking.html')


def events(request):
    return render(request, 'events.html')


def promotions(request):
    return render(request, 'promotions.html')


def album(request):
    return render(request, 'album.html')


def login(request):
    return render(request, 'login.html')


def register(request):
    return render(request, 'register.html')


def cabinet(request):
    return render(request, 'cabinet.html')
