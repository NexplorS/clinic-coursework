"""
Главный роутинг проекта.

Все адреса API начинаются с /api/ и разбиты по приложениям:
    /api/auth/...           - регистрация, вход (JWT), личный кабинет   (accounts)
    /api/patients/...       - пациенты для администратора               (accounts)
    /api/specialties/...    - специальности                             (doctors)
    /api/doctors/...        - врачи, свободное время, отзывы            (doctors)
    /api/appointments/...   - записи на приём, история, оценка          (appointments)
    /api/reviews/...        - оценки за приём                           (appointments)
    /api/announcements/...  - доска объявлений: события, акции          (content)
    /api/album/...          - альбом клиники                            (content)
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from core.views import api_root

urlpatterns = [
    path(f'{settings.ADMIN_URL}/', admin.site.urls),

    # главная страница сервера сразу ведёт на список адресов API
    path('', RedirectView.as_view(url='/api/')),
    path('api/', api_root, name='api-root'),

    path('api/', include('accounts.urls')),
    path('api/', include('doctors.urls')),
    path('api/', include('appointments.urls')),
    path('api/', include('content.urls')),

    # вход в браузерную версию API (кнопка Log in справа сверху)
    path('api-auth/', include('rest_framework.urls')),
]

# в режиме разработки Django сам раздаёт загруженные картинки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# заголовки админ-панели
admin.site.site_header = 'Клиника «Здоровье» — администрирование'
admin.site.site_title = 'Клиника «Здоровье»'
admin.site.index_title = 'Управление клиникой'
