"""
Главный роутинг проекта: все адреса сайта и API в одном месте (как на уроках).

Страницы сайта (шаблоны в client/templates)       - pages
    /  /doctors/  /booking/  /events/  /promotions/  /album/  /login/  /register/  /cabinet/

API - все адреса начинаются с /api/v1/:
    /api/v1/                     - список всех разделов                       (core)
    /api/v1/auth/...             - регистрация, вход (JWT), личный кабинет   (accounts)
    /api/v1/patients/...         - пациенты для администратора               (accounts)
    /api/v1/specialties/...      - специальности                             (doctors)
    /api/v1/doctors/...          - врачи, свободное время, отзывы, история   (doctors)
    /api/v1/appointments/...     - записи на приём, история, оценка          (appointments)
    /api/v1/reviews/...          - оценки за приём                           (appointments)
    /api/v1/announcements/...    - доска объявлений: события, акции          (content)
    /api/v1/album/...            - альбом клиники                            (content)

<int:pk> - номер объекта в адресе, например /api/v1/doctors/3/ -> pk=3
Админ-панель спрятана по секретному адресу из .env (SECRET_ADMIN_URL), на трёх языках:
/ru/<адрес>/, /uz/<адрес>/, /en/<адрес>/. Старый /admin/ отдаёт 404.
"""
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.utils.translation import gettext_lazy as _
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts import views as accounts_views
from appointments import views as appointments_views
from content import views as content_views
from core import views as core_views
from doctors import views as doctors_views
from pages import views as pages_views

urlpatterns = [
    # ---------------------------------------- СТРАНИЦЫ САЙТА ----------------------------------------
    path('', pages_views.home, name='home'),
    path('doctors/', pages_views.doctors, name='doctors'),
    path('booking/', pages_views.booking, name='booking'),
    path('events/', pages_views.events, name='events'),
    path('promotions/', pages_views.promotions, name='promotions'),
    path('album/', pages_views.album, name='album'),
    path('login/', pages_views.login, name='login'),
    path('register/', pages_views.register, name='register'),
    path('cabinet/', pages_views.cabinet, name='cabinet'),

    # смена языка (set_language), как в проекте AutoSalon
    path('i18n/', include('django.conf.urls.i18n')),
    # вход в браузерную версию API (кнопка Log in справа сверху)
    path('api-auth/', include('rest_framework.urls')),

    # ---------------------------------------- API: СТАРТОВАЯ СТРАНИЦА ----------------------------------------
    path('api/v1/', core_views.ApiRootView.as_view(), name='api_root'),

    # ---------------------------------------- API: РЕГИСТРАЦИЯ, ВХОД (JWT), КАБИНЕТ ----------------------------------------
    path('api/v1/auth/register/', accounts_views.RegisterView.as_view(), name='api_register'),
    path('api/v1/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),   # получить access + refresh
    path('api/v1/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),        # обновить access
    path('api/v1/auth/me/', accounts_views.MeView.as_view(), name='api_me'),               # личный кабинет

    # ---------------------------------------- API: ПАЦИЕНТЫ (ДЛЯ АДМИНИСТРАТОРА) ----------------------------------------
    path('api/v1/patients/', accounts_views.PatientListView.as_view(), name='api_patients'),
    path('api/v1/patients/<int:pk>/', accounts_views.PatientDetailView.as_view()),
    path('api/v1/patients/<int:pk>/appointments/', accounts_views.PatientAppointmentsView.as_view()),

    # ---------------------------------------- API: СПЕЦИАЛЬНОСТИ И ВРАЧИ ----------------------------------------
    path('api/v1/specialties/', doctors_views.SpecialtyListView.as_view(), name='api_specialties'),
    path('api/v1/specialties/<int:pk>/', doctors_views.SpecialtyDetailView.as_view()),
    path('api/v1/doctors/', doctors_views.DoctorListView.as_view(), name='api_doctors'),
    path('api/v1/doctors/<int:pk>/', doctors_views.DoctorDetailView.as_view()),
    path('api/v1/doctors/<int:pk>/free-slots/', doctors_views.DoctorFreeSlotsView.as_view()),
    path('api/v1/doctors/<int:pk>/reviews/', doctors_views.DoctorReviewsView.as_view()),
    path('api/v1/doctors/<int:pk>/appointments/', doctors_views.DoctorAppointmentsView.as_view()),

    # ---------------------------------------- API: ЗАПИСИ НА ПРИЁМ И ОЦЕНКИ ----------------------------------------
    path('api/v1/appointments/', appointments_views.AppointmentListView.as_view(), name='api_appointments'),
    path('api/v1/appointments/upcoming/', appointments_views.AppointmentUpcomingView.as_view()),
    path('api/v1/appointments/history/', appointments_views.AppointmentHistoryView.as_view()),
    path('api/v1/appointments/<int:pk>/', appointments_views.AppointmentDetailView.as_view()),
    path('api/v1/appointments/<int:pk>/review/', appointments_views.AppointmentReviewView.as_view()),
    path('api/v1/reviews/', appointments_views.ReviewListView.as_view(), name='api_reviews'),
    path('api/v1/reviews/<int:pk>/', appointments_views.ReviewDetailView.as_view()),

    # ---------------------------------------- API: ДОСКА ОБЪЯВЛЕНИЙ И АЛЬБОМ ----------------------------------------
    path('api/v1/announcements/', content_views.AnnouncementListView.as_view(), name='api_announcements'),
    path('api/v1/announcements/<int:pk>/', content_views.AnnouncementDetailView.as_view()),
    path('api/v1/album/', content_views.AlbumListView.as_view(), name='api_album'),
    path('api/v1/album/<int:pk>/', content_views.AlbumDetailView.as_view()),
]

# Админка с языком в адресе: /ru/<SECRET_ADMIN_URL>/, /uz/.../, /en/.../ (адрес - в .env)
urlpatterns += i18n_patterns(
    path(f'{settings.ADMIN_URL}/', admin.site.urls),
)

# Админка спрятана: старый адрес /admin/ (и /ru/admin/ ...) отдаёт обычную страницу 404.
# Без этого при DEBUG=True Django показал бы отладочную 404 со списком всех адресов - и секретным тоже.
if settings.ADMIN_URL != 'admin':
    languages = '|'.join(code for code, name in settings.LANGUAGES)
    urlpatterns += [re_path(rf'^(?:(?:{languages})/)?admin(?:/|$)', core_views.not_found)]

# в режиме разработки Django сам раздаёт загруженные картинки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# заголовки админ-панели
admin.site.site_header = _('Клиника «Здоровье» — администрирование')
admin.site.site_title = _('Клиника «Здоровье»')
admin.site.index_title = _('Управление клиникой')
