"""
Маршруты страниц сайта.
app_name = 'pages' - в шаблонах ссылки пишутся так: {% url 'pages:doctors' %}
"""
from django.urls import path

from . import views

app_name = 'pages'

urlpatterns = [
    path('', views.home, name='home'),
    path('doctors/', views.doctors, name='doctors'),
    path('booking/', views.booking, name='booking'),
    path('events/', views.events, name='events'),
    path('promotions/', views.promotions, name='promotions'),
    path('album/', views.album, name='album'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('cabinet/', views.cabinet, name='cabinet'),
]
