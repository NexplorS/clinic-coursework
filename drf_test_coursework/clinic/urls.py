"""
Главный роутинг проекта.

Все адреса API начинаются с /api/v1/ и разбиты по приложениям:
    /api/v1/                   - список всех разделов                       (core)
    /api/v1/auth/...           - регистрация, вход (JWT), личный кабинет   (accounts)
    /api/v1/patients/...       - пациенты для администратора               (accounts)
    /api/v1/specialties/...    - специальности                             (doctors)
    /api/v1/doctors/...        - врачи, свободное время, отзывы            (doctors)
    /api/v1/appointments/...   - записи на приём, история, оценка          (appointments)
    /api/v1/reviews/...        - оценки за приём                           (appointments)
    /api/v1/announcements/...  - доска объявлений: события, акции          (content)
    /api/v1/album/...          - альбом клиники                            (content)

Админ-панель открывается на трёх языках: /ru/admin/, /uz/admin/, /en/admin/
Сайт (папка client) в режиме разработки открывается по адресу /site/ - главная страница сервера ведёт туда.
"""
import mimetypes

from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.utils.translation import gettext_lazy as _
from django.views.generic import RedirectView
from django.views.static import serve

from core.views import ApiRootView

urlpatterns = [
    # главная страница сервера ведёт на сайт клиники (/site/index.html)
    path('', RedirectView.as_view(url='/site/index.html', permanent=False)),
    path('api/v1/', ApiRootView.as_view(), name='api-root'),

    # смена языка (set_language), как в проекте AutoSalon
    path('i18n/', include('django.conf.urls.i18n')),

    path('api/v1/', include('accounts.urls')),
    path('api/v1/', include('doctors.urls')),
    path('api/v1/', include('appointments.urls')),
    path('api/v1/', include('content.urls')),

    # вход в браузерную версию API (кнопка Log in справа сверху)
    path('api-auth/', include('rest_framework.urls')),
]

# Админка с языком в адресе: /ru/admin/, /uz/admin/, /en/admin/
urlpatterns += i18n_patterns(
    path(f'{settings.ADMIN_URL}/', admin.site.urls),
)

# в режиме разработки Django сам раздаёт загруженные картинки и файлы сайта
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

    # Windows иногда отдаёт .js как text/plain, а браузер не запускает модули с таким типом
    mimetypes.add_type('text/javascript', '.js')
    urlpatterns += [
        path('site/', RedirectView.as_view(url='/site/index.html', permanent=False)),
        re_path(r'^site/(?P<path>.+)$', serve, {'document_root': settings.CLIENT_DIR}),
    ]

# заголовки админ-панели
admin.site.site_header = _('Клиника «Здоровье» — администрирование')
admin.site.site_title = _('Клиника «Здоровье»')
admin.site.index_title = _('Управление клиникой')
