"""
Настройки проекта «Клиника» (курсовая работа по Django REST Framework).

Все секретные данные (подключение к БД, секретный ключ, адрес админки)
берутся из файла .env, чтобы не хранить их в коде и на GitHub.
Пример файла лежит рядом: .env.example
"""
import mimetypes
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

# override=True: значения из .env важнее старых переменных окружения - иначе сервер после
# автоперезапуска продолжал бы работать со старыми значениями, пока его не остановишь вручную
load_dotenv(override=True)

# Папка drf_test_coursework/
BASE_DIR = Path(__file__).resolve().parent.parent

# Папка сайта client/ (рядом с drf_test_coursework): templates - HTML-страницы, static - CSS и JS
CLIENT_DIR = BASE_DIR.parent / 'client'


# ---------------------------------------- БЕЗОПАСНОСТЬ ----------------------------------------

SECRET_KEY = os.getenv(
    'SECRET_KEY',
    'django-insecure-j(8@lq42c601130d_i&xhlhksr@j2t!jp@93q6-g&oy21c8c9!',
)

# В .env пишем DEBUG=True для разработки
DEBUG = os.getenv('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# Адрес админ-панели берём из .env, чтобы его нельзя было просто угадать (/admin/)
ADMIN_URL = os.getenv('SECRET_ADMIN_URL', 'admin')

# ---------- Защита админ-панели (django-axes) ----------
# Axes считает неверные пароли при входе в админку. После 5 ошибок подряд с одного IP-адреса
# вход в админку с этого адреса закрывается на 1 час (страница core/views.py -> admin_lockout).
# Снять блокировку сразу: python manage.py axes_reset
AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',         # сначала проверка: не заблокирован ли вход
    'django.contrib.auth.backends.ModelBackend',   # обычная проверка логина и пароля
]
AXES_ONLY_ADMIN_SITE = True          # считаем только вход в админку (сайт входит по JWT)
AXES_FAILURE_LIMIT = 5               # сколько неверных паролей подряд можно ввести
AXES_LOCKOUT_PARAMETERS = ['ip_address']   # блокируем IP-адрес, с которого подбирают пароль
AXES_COOLOFF_TIME = 1                # на сколько часов закрывается вход
AXES_RESET_ON_SUCCESS = True         # удачный вход обнуляет счётчик ошибок
AXES_LOCKOUT_CALLABLE = 'core.views.admin_lockout'   # страница блокировки в оформлении админки


# ---------------------------------------- ПРИЛОЖЕНИЯ ----------------------------------------

INSTALLED_APPS = [
    'corsheaders',
    'rest_framework',
    'rest_framework_simplejwt',
    'django_filters',
    'axes',                                   # защита админки от подбора пароля

    # pages стоит раньше django.contrib.staticfiles: его команда runserver заменяет стандартную
    # и отдаёт CSS/JS без кэша (см. pages/management/commands/runserver.py)
    'pages.apps.PagesConfig',                 # страницы сайта: /, /doctors/, /cabinet/ ...

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Наши приложения
    'core.apps.CoreConfig',                   # общие permissions, пагинация, команды
    'accounts.apps.AccountsConfig',           # пациенты: регистрация, профиль
    'doctors.apps.DoctorsConfig',             # специальности и врачи
    'appointments.apps.AppointmentsConfig',   # записи на приём и оценки
    'content.apps.ContentConfig',             # доска объявлений и альбом клиники
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # должен стоять как можно выше
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    # выбирает язык ответа: по адресу (/uz/admin/) или по заголовку Accept-Language от клиента
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'axes.middleware.AxesMiddleware',         # django-axes: показывает страницу блокировки (стоит последним)
]

ROOT_URLCONF = 'clinic.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # templates - своя версия шаблона админки (переключатель языка RU / UZ / EN)
        # client/templates - страницы сайта
        'DIRS': [BASE_DIR / 'templates', CLIENT_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'clinic.wsgi.application'


# ---------------------------------------- БАЗА ДАННЫХ ----------------------------------------
# PostgreSQL. Данные для подключения лежат в .env

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DATABASE_NAME'),
        'USER': os.getenv('DATABASE_USER'),
        'PASSWORD': os.getenv('DATABASE_PASSWORD'),
        'HOST': os.getenv('DATABASE_HOST', 'localhost'),
        'PORT': os.getenv('DATABASE_PORT', '5432'),
    }
}


# ---------------------------------------- ПАРОЛИ ----------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ---------------------------------------- ЯЗЫКИ (МУЛЬТИЯЗЫЧНОСТЬ) ----------------------------------------
# Тексты в коде пишем по-русски внутри _('...'), а переводы лежат в папке locale/:
#   locale/uz/LC_MESSAGES/django.po  - узбекский
#   locale/en/LC_MESSAGES/django.po  - английский
# Клиент отправляет заголовок Accept-Language: uz - и API отвечает на узбекском.

LANGUAGE_CODE = 'ru'

LANGUAGES = [
    ('ru', 'Русский'),
    ('uz', 'Oʻzbekcha'),
    ('en', 'English'),
]

LOCALE_PATHS = [BASE_DIR / 'locale']

USE_I18N = True

# Часовой пояс клиники: от него зависит, какая запись уже «прошла», а какая ещё впереди
TIME_ZONE = os.getenv('TIME_ZONE', 'Asia/Tashkent')

USE_TZ = True


# ---------------------------------------- СТАТИКА И ФАЙЛЫ ----------------------------------------

STATIC_URL = 'static/'
# CSS и JS сайта: client/static/css/style.css -> /static/css/style.css
STATICFILES_DIRS = [CLIENT_DIR / 'static']

# {% static %} добавляет к адресу ?v=<время изменения файла>, чтобы браузер не брал старый CSS из кэша
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'pages.storage.VersionedStaticFilesStorage'},
}

# Windows иногда отдаёт .js как text/plain, и браузер не запускает модуль (type="module")
mimetypes.add_type('text/javascript', '.js', True)

# Загруженные картинки: фото врачей, альбом, объявления
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ---------------------------------------- CORS (origin) ----------------------------------------
# Наш сайт отдаёт тот же Django (http://127.0.0.1:8000), ему CORS не нужен.
# Список нужен, если клиент открыть отдельно на другом порту: тогда браузеру
# нужно разрешение ходить к API. Здесь перечислены адреса, откуда можно делать запросы.

CORS_ALLOWED_ORIGINS = [
    'http://localhost:5500',      # Live Server (VS Code) / python -m http.server 5500
    'http://127.0.0.1:5500',
    'http://localhost:63342',     # встроенный сервер PyCharm / WebStorm
    'http://127.0.0.1:63342',
    'http://localhost:63343',
    'http://127.0.0.1:63343',
]


# ---------------------------------------- DJANGO REST FRAMEWORK ----------------------------------------

REST_FRAMEWORK = {
    # Клиент авторизуется JWT-токеном, а в браузерной версии API можно войти через сессию админки
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    # По умолчанию всё закрыто. Каждый view сам открывает то, что можно смотреть всем
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    # Фильтры: ?specialty=1 (DjangoFilterBackend), ?search=Иванов (SearchFilter), ?ordering=-experience
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    # Пагинация по умолчанию для всех списков
    'DEFAULT_PAGINATION_CLASS': 'core.paginators.StandardResultsSetPagination',
    # Время отдаём в виде 09:30 вместо 09:30:00
    'TIME_FORMAT': '%H:%M',
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=2),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}


# ---------------------------------------- НАСТРОЙКИ ЗАПИСИ НА ПРИЁМ ----------------------------------------

APPOINTMENT_SLOT_MINUTES = 30        # длительность одного приёма
APPOINTMENT_DAYS_AHEAD = 60          # на сколько дней вперёд можно записаться
CLINIC_WORKING_DAYS = [0, 1, 2, 3, 4, 5]  # пн - сб (0 = понедельник, 6 = воскресенье)
