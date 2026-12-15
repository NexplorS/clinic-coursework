# Клиника «Здоровье» — API записи на приём

Курсовая работа по Django REST Framework.
Проект состоит из двух частей:

- **drf_test_coursework** — REST API на Django + DRF: пациенты, врачи, записи на приём, оценки, доска объявлений, альбом. База данных PostgreSQL, авторизация по JWT-токенам, админ-панель с несколькими ролями администраторов.
- **client** — сайт на HTML + JavaScript (без фреймворков), который работает с API через `fetch`. Страницы отдаёт тот же Django по маршрутам `/`, `/doctors/`, `/booking/`, `/cabinet/` и т.д. (приложение `pages`).

Сайт, API и админка работают на трёх языках: русский, узбекский и английский.

## Возможности

**Пациент**
- регистрируется и входит на сайт (JWT);
- смотрит список врачей с поиском, фильтром по специальности и отзывами;
- записывается на приём: выбирает врача, дату, свободное время и пишет причину посещения;
- переносит запись на другое время или отменяет её, если не может прийти;
- смотрит предстоящие приёмы и историю посещений;
- ставит оценку (1–5 звёзд и комментарий) за прошедший приём;
- редактирует свои данные в личном кабинете.

**Администратор** (админ-панель Django и API)
- список всех пациентов клиники и история посещений каждого пациента;
- история приёмов каждого врача и его средняя оценка;
- все оценки, которые поставили пациенты;
- удаление записей пациентов;
- редактирование списка врачей, доски объявлений (объявления, события, акции) и альбома клиники.

**Клиент (сайт)**: домашняя страница, регистрация и вход, личный кабинет, врачи, запись на приём, события, акции, альбом.
В шапке сайта — выбор языка (RU / UZ / EN) и переключатель светлой и тёмной темы.

## Технологии

| Часть | Что используется |
|---|---|
| Backend | Python 3, Django 6, Django REST Framework, Simple JWT, django-filter, django-cors-headers, Pillow |
| База данных | PostgreSQL (psycopg) |
| Frontend | HTML, CSS, JavaScript (ES-модули, `fetch`) |
| Мультиязычность | Django i18n (`LocaleMiddleware`, `.po`/`.mo`), свои словари в клиенте |

## Структура проекта

```
clinic_coursework/
├── drf_test_coursework/
│   ├── clinic/            # настройки и urls.py — все адреса (path) сайта и API
│   ├── core/              # стартовая страница API, общие permissions, пагинация,
│   │                      # команды create_roles, seed_demo и compile_po
│   ├── accounts/          # регистрация, личный кабинет, список пациентов
│   ├── doctors/           # специальности и врачи, свободное время, отзывы о враче
│   ├── appointments/      # записи на приём, история, оценки за приём, filters.py
│   ├── content/           # доска объявлений (события, акции) и альбом
│   ├── pages/             # страницы сайта: функции render(шаблон), свой runserver без кэша CSS/JS
│   ├── locale/            # переводы: ru, uz, en (django.po и скомпилированный django.mo)
│   ├── templates/admin/   # шапка админки с выбором языка
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example       # пример файла с настройками
└── client/
    ├── templates/         # страницы сайта (шаблоны Django): index.html, doctors.html, ...
    └── static/
        ├── css/style.css  # стили: чёрное боковое меню, карточки, спокойная палитра
        └── js/
            ├── config.js      # адрес API
            ├── i18n.js        # мультиязычность: выбор языка, функция t(), перевод страницы
            ├── locale/        # словари uz.js и en.js (ключ - русский текст)
            ├── api.js         # подключение к API: fetch, JWT, обновление токена, язык, ошибки
            ├── auth.js        # регистрация, вход, выход
            ├── tokens.js      # хранение токенов
            ├── utils.js       # общие функции (даты, экранирование, ошибки форм)
            ├── components/    # боковое меню, иконки, подвал, карточки, пагинация, модальное окно, уведомления, тема
            └── pages/         # скрипт для каждой страницы
```

## Запуск

### 1. База данных

Создайте базу в PostgreSQL (через pgAdmin или в терминале):

```powershell
psql -U postgres -c "CREATE DATABASE clinic_db;"
```

### 2. API (drf_test_coursework)

```powershell
cd drf_test_coursework
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Откройте `drf_test_coursework/.env` и впишите пароль от PostgreSQL. Затем:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

`seed_demo` создаёт роли администраторов, демо-аккаунты, врачей, записи, оценки, объявления и фото альбома.
Без демо-данных можно только создать роли (`python manage.py create_roles`) и суперпользователя (`python manage.py createsuperuser`).

Сайт: http://127.0.0.1:8000/ — отдельно запускать ничего не нужно.
API: http://127.0.0.1:8000/api/v1/ — список всех адресов.
Админ-панель: http://127.0.0.1:8000/admin/ — перекидывает на `/ru/admin/`, `/uz/admin/` или `/en/admin/`
(адрес `admin` меняется в `.env`, параметр `SECRET_ADMIN_URL`).

### 3. Сайт (client)

Страницы сайта отдаёт Django, поэтому после `runserver` сайт уже открыт на http://127.0.0.1:8000/.

| Адрес | Шаблон | Страница |
|---|---|---|
| `/` | `index.html` | главная |
| `/doctors/` | `doctors.html` | врачи |
| `/booking/` | `booking.html` | запись на приём (`?doctor=3` — врач выбран, `?edit=15` — перенос) |
| `/events/` | `events.html` | события |
| `/promotions/` | `promotions.html` | акции |
| `/album/` | `album.html` | альбом |
| `/login/` | `login.html` | вход |
| `/register/` | `register.html` | регистрация |
| `/cabinet/` | `cabinet.html` | личный кабинет |

Маршруты — `drf_test_coursework/clinic/urls.py`, функции страниц — `pages/views.py`, шаблоны — `client/templates`, CSS и JS — `client/static`
(подключены в `settings.py`: `TEMPLATES['DIRS']` и `STATICFILES_DIRS`).
Данные страница загружает сама из `/api/v1/`. Если клиент открыть с другого адреса, этот адрес нужно добавить в `CORS_ALLOWED_ORIGINS`.

### 4. Тесты

```powershell
cd drf_test_coursework
python manage.py test
```

40 автотестов проверяют регистрацию, JWT, права ролей, запись на приём, перенос, отмену, историю, оценки,
фильтры и поиск, переводы API и админки на три языка, а также что каждая страница сайта открывается.
Для тестов пользователь PostgreSQL должен иметь право создавать базы (у `postgres` оно есть).

## Postman

Коллекция со всеми запросами к API: `postman/clinic_api.postman_collection.json` (Import в Postman).
Токен после входа и номера созданных объектов сохраняются в переменные коллекции автоматически,
у каждого запроса есть проверка статуса ответа. Папки запускаются по порядку или все сразу через Run.

## Демо-аккаунты

Пароль у всех: `clinic12345` (только для локального показа).

| Логин | Кто | Что может |
|---|---|---|
| `admin` | Суперпользователь | всё |
| `manager` | Старший администратор | врачи и специальности, доска объявлений, альбом, просмотр пациентов и записей, удаление отзывов |
| `registrar` | Регистратура | пациенты, все записи на приём (просмотр, изменение, удаление), просмотр оценок |
| `content` | Контент-менеджер | только доска объявлений и альбом |
| `patient` | Пациент Анна Смирнова | запись на приём, кабинет, оценки |
| `ivanov`, `petrova`, `kim` | Пациенты | то же самое |

Роли — это группы Django (`python manage.py create_roles`). API проверяет те же права, что и админка, поэтому у сотрудника одинаковый доступ и там, и там.

## API

Все адреса начинаются с `http://127.0.0.1:8000/api/v1/` и прописаны в `clinic/urls.py` через `path()`, как на уроках: для каждого адреса свой класс view (`APIView` или `generics`), роутеры не используются.
Для закрытых адресов нужен заголовок `Authorization: Bearer <access-токен>`.
Язык ответа (сообщения об ошибках, названия полей) выбирается заголовком `Accept-Language: ru | uz | en`.

### Авторизация и кабинет

| Метод | Адрес | Доступ | Описание |
|---|---|---|---|
| POST | `auth/register/` | все | регистрация пациента |
| POST | `auth/login/` | все | вход, возвращает `access` и `refresh` токены |
| POST | `auth/refresh/` | все | новый `access` по `refresh` |
| GET / PUT / PATCH | `auth/me/` | вошедший | личный кабинет: мои данные |

### Врачи

| Метод | Адрес | Доступ | Описание |
|---|---|---|---|
| GET | `specialties/` | все | специальности |
| GET | `doctors/?specialty=1&search=Орлова&ordering=-rating` | все | список врачей с оценкой |
| GET | `doctors/{id}/` | все | один врач |
| POST / PUT / PATCH / DELETE | `doctors/`, `doctors/{id}/` | право на модель Doctor | управление врачами |
| GET | `doctors/{id}/free-slots/?date=2026-12-15` | все | свободное время на дату |
| GET | `doctors/{id}/reviews/` | все | отзывы о враче |
| GET | `doctors/{id}/appointments/` | сотрудник | история приёмов врача |

### Записи на приём и оценки

| Метод | Адрес | Доступ | Описание |
|---|---|---|---|
| GET | `appointments/` | вошедший | мои записи (сотрудник видит все, фильтры `?doctor=`, `?patient=`, `?date=`) |
| POST | `appointments/` | вошедший | записаться: `doctor`, `date`, `time`, `reason` |
| GET / PUT / PATCH | `appointments/{id}/` | владелец / сотрудник | посмотреть, перенести |
| DELETE | `appointments/{id}/` | владелец / сотрудник | отменить запись |
| GET | `appointments/upcoming/` | вошедший | предстоящие приёмы |
| GET | `appointments/history/` | вошедший | история посещений |
| POST | `appointments/{id}/review/` | владелец | оценка за прошедший приём: `rating`, `comment` |
| GET | `reviews/` | вошедший | мои оценки (сотрудник видит все, `?appointment__doctor=`, `?rating=`) |
| PUT / PATCH / DELETE | `reviews/{id}/` | владелец / сотрудник | изменить или удалить оценку |

### Пациенты (для администратора)

| Метод | Адрес | Доступ | Описание |
|---|---|---|---|
| GET | `patients/?search=Иванов` | сотрудник с правом просмотра | список пациентов |
| GET | `patients/{id}/` | то же | один пациент |
| GET | `patients/{id}/appointments/` | то же | история посещений пациента |

### Доска объявлений и альбом

| Метод | Адрес | Доступ | Описание |
|---|---|---|---|
| GET | `announcements/?kind=event` | все | события (`promo` — акции, `news` — объявления) |
| POST / PUT / PATCH / DELETE | `announcements/`, `announcements/{id}/` | контент-менеджер | управление доской |
| GET | `album/` | все | фото альбома (по 9 на странице) |
| POST / PUT / PATCH / DELETE | `album/`, `album/{id}/` | контент-менеджер | управление альбомом (multipart/form-data) |

### Правила записи на приём

- нельзя записаться на прошедшую дату и дальше чем на 60 дней вперёд;
- клиника работает с понедельника по субботу, приём длится 30 минут;
- время должно попадать в рабочие часы врача;
- к врачу на одно время может записаться только один пациент;
- перенести или отменить можно только будущий приём;
- оценить можно только прошедший приём и только один раз.

### Фильтры, поиск и сортировка

Подключены глобально в `REST_FRAMEWORK` (`DjangoFilterBackend`, `SearchFilter`, `OrderingFilter`):

| Адрес | Фильтры | `?search=` | `?ordering=` |
|---|---|---|---|
| `specialties/` | — | название | — |
| `doctors/` | `specialty` | ФИО, специальность | `last_name`, `experience`, `rating` |
| `appointments/` | `doctor`, `patient`, `date` | причина, фамилия врача или пациента | `date`, `time`, `created_at` |
| `reviews/` | `appointment__doctor`, `rating` | — | `rating`, `created_at` |
| `patients/` | — | ФИО, логин, телефон | `user__last_name`, `appointments_count` |
| `announcements/` | `kind`, `is_published` | заголовок, текст | `created_at`, `date` |
| `album/` | — | название, описание | — |

Минус перед полем — сортировка по убыванию: `doctors/?ordering=-experience`.

### Пример: запись на приём через API

```http
POST /api/v1/auth/login/
Content-Type: application/json

{"username": "patient", "password": "clinic12345"}
```

Ответ: `{"refresh": "...", "access": "..."}`. Дальше:

```http
POST /api/v1/appointments/
Authorization: Bearer <access>
Content-Type: application/json

{"doctor": 1, "date": "2026-12-15", "time": "10:30", "reason": "Плановый осмотр"}
```

Пагинация во всех списках: `?page=2&page_size=10`. В ответе есть `count`, `total_pages`, `current_page`, `next`, `previous`, `results`.

## Мультиязычность

Три языка: русский (основной), узбекский и английский. Сделано так же, как на уроках: Django i18n.

**API и админка**
- в `settings.py`: `LocaleMiddleware`, `LANGUAGE_CODE = 'ru'`, `LANGUAGES`, `LOCALE_PATHS`;
- все тексты в коде (названия полей и моделей, ошибки, права) обёрнуты в `_()` (`gettext_lazy`);
- переводы лежат в `drf_test_coursework/locale/<язык>/LC_MESSAGES/django.po`; ключ — русский текст;
- в узбекском переводе Django и DRF не хватает части строк, поэтому они тоже добавлены в `locale/uz`;
- API выбирает язык по заголовку `Accept-Language`, клиент отправляет его в каждом запросе;
- админка подключена через `i18n_patterns`: `/ru/admin/`, `/uz/admin/`, `/en/admin/`,
  в шапке админки есть выбор языка (форма на `set_language`, адрес `/i18n/setlang/`).

После правки `.po` файлы нужно скомпилировать в `.mo`:

```powershell
python manage.py compile_po
```

Это своя команда проекта (`core/management/commands/compile_po.py`): стандартная `compilemessages`
требует программу GNU gettext, которой обычно нет в Windows. Если gettext установлен, можно использовать и её.

**Клиент**
- `client/static/js/i18n.js` — выбранный язык хранится в `localStorage`, функция `t('Русский текст')` возвращает перевод;
- `client/static/js/locale/uz.js` и `client/static/js/locale/en.js` — словари, ключ в них — русский текст;
- в HTML переводимые элементы отмечены атрибутом `data-i18n` (и `data-i18n-placeholder` для подсказок в полях);
- даты выводятся на выбранном языке.

Данные из базы (ФИО врачей, специальности, тексты объявлений и альбома) хранятся на русском и не переводятся.

## Тема оформления

Слева — чёрная боковая панель с меню (`client/static/js/components/header.js`), на телефоне она
становится полоской сверху с кнопкой ☰. Кнопка ☾ / ☀ внизу панели переключает светлую и тёмную тему
(`client/static/js/components/theme.js`). Выбор сохраняется в `localStorage`. Обе палитры спокойные,
без ярких цветов: все цвета заданы CSS-переменными в начале `client/static/css/style.css`,
тёмная тема переопределяет их в `body.dark-theme`.

`python manage.py runserver` в этом проекте — своя команда (`pages/management/commands/runserver.py`):
CSS и JS отдаются с `Cache-Control: no-cache`, чтобы браузер не показывал старые стили после изменений.
