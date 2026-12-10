"""
Заполнение базы демонстрационными данными для показа проекта.

Запуск:            python manage.py seed_demo
Пересоздать всё:   python manage.py seed_demo --reset

Создаёт группы прав, учётные записи администраторов и пациентов,
врачей с фото, записи на приём (прошедшие и будущие) с оценками,
объявления, события, акции и фото для альбома.
Картинки рисуются библиотекой Pillow, поэтому интернет не нужен.
"""
import io
import random
from datetime import date, time, timedelta

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from accounts.models import PatientProfile
from appointments.models import Appointment, Review
from appointments.utils import get_day_slots
from content.models import AlbumPhoto, Announcement
from doctors.models import Doctor, Specialty

# Пароль всех демо-аккаунтов. Только для локального показа!
DEMO_PASSWORD = 'clinic12345'

# Спокойные (не яркие) цвета для картинок - те же, что в стилях клиента
SOFT_COLORS = ['#8fa8a3', '#a3b1c2', '#b8a99a', '#9aab8f', '#b5a3b8', '#a7b8b1', '#c2b49a', '#9fb0b8']

STAFF = [
    # логин, имя, фамилия, группа (None = суперпользователь)
    ('admin', 'Главный', 'Администратор', None),
    ('manager', 'Ольга', 'Николаева', 'Старший администратор'),
    ('registrar', 'Елена', 'Соколова', 'Регистратура'),
    ('content', 'Артём', 'Лебедев', 'Контент-менеджер'),
]

PATIENTS = [
    # логин, имя, фамилия, телефон, год рождения
    ('patient', 'Анна', 'Смирнова', '+7 701 111 22 33', 1995),
    ('ivanov', 'Иван', 'Иванов', '+7 702 222 33 44', 1988),
    ('petrova', 'Мария', 'Петрова', '+7 705 333 44 55', 1979),
    ('kim', 'Дмитрий', 'Ким', '+7 707 444 55 66', 2001),
]

SPECIALTIES = {
    'Терапевт': 'Первичный осмотр, диагностика и лечение общих заболеваний.',
    'Стоматолог': 'Лечение и профилактика заболеваний зубов и дёсен.',
    'Кардиолог': 'Диагностика и лечение заболеваний сердца и сосудов.',
    'Невролог': 'Головные боли, проблемы со сном, боли в спине.',
    'Педиатр': 'Наблюдение и лечение детей от рождения до 18 лет.',
    'Офтальмолог': 'Проверка зрения, подбор очков и линз.',
}

DOCTORS = [
    # фамилия, имя, отчество, специальность, стаж, кабинет, начало, конец, описание
    ('Орлова', 'Наталья', 'Сергеевна', 'Терапевт', 15, '101', 9, 17,
     'Врач высшей категории. Ведёт приём взрослых пациентов, занимается профилактикой.'),
    ('Ахметов', 'Руслан', 'Маратович', 'Терапевт', 7, '102', 12, 20,
     'Специализируется на заболеваниях органов дыхания и ЖКТ.'),
    ('Белова', 'Ирина', 'Андреевна', 'Стоматолог', 12, '205', 9, 15,
     'Лечение кариеса, эстетическая реставрация зубов, профессиональная гигиена.'),
    ('Ким', 'Сергей', 'Викторович', 'Стоматолог', 9, '206', 13, 19,
     'Стоматолог-хирург. Удаление зубов, имплантация.'),
    ('Васильев', 'Андрей', 'Петрович', 'Кардиолог', 20, '301', 9, 14,
     'Кандидат медицинских наук. ЭКГ, суточное мониторирование давления.'),
    ('Жукова', 'Татьяна', 'Олеговна', 'Невролог', 11, '304', 10, 18,
     'Лечение головных болей, остеохондроза, нарушений сна.'),
    ('Григорьева', 'Алина', 'Игоревна', 'Педиатр', 8, '110', 8, 14,
     'Детский врач. Плановые осмотры, прививки, справки в школу и сад.'),
    ('Морозов', 'Павел', 'Денисович', 'Офтальмолог', 6, '402', 11, 17,
     'Проверка остроты зрения, подбор очков и контактных линз.'),
]

# причины визита для каждой специальности
REASONS = {
    'Терапевт': ['Плановый профилактический осмотр', 'Кашель и температура', 'Нужна справка для работы',
                 'Повторный приём после анализов'],
    'Стоматолог': ['Болит зуб, реагирует на холодное', 'Профессиональная чистка зубов', 'Кровоточат дёсны'],
    'Кардиолог': ['Повышенное давление по утрам', 'Боли в области сердца при нагрузке', 'Расшифровка ЭКГ'],
    'Невролог': ['Головная боль последние несколько дней', 'Боль в спине', 'Плохо сплю'],
    'Педиатр': ['Плановый осмотр ребёнка', 'Справка в детский сад', 'У ребёнка насморк и кашель'],
    'Офтальмолог': ['Ухудшилось зрение, нужно подобрать очки', 'Глаза краснеют и устают', 'Плановая проверка зрения'],
}

COMMENTS = [
    (5, 'Очень внимательный врач, всё подробно объяснил.'),
    (5, 'Приняли вовремя, рекомендации понятные. Спасибо!'),
    (4, 'Хороший специалист, но пришлось немного подождать.'),
    (5, 'Лучший врач, к которому я ходил. Рекомендую.'),
    (4, 'Всё хорошо, назначили лечение, стало лучше.'),
    (3, 'Приём прошёл нормально, но хотелось бы больше времени.'),
]

ANNOUNCEMENTS = [
    # вид, заголовок, текст, сдвиг даты начала (дней от сегодня), длительность акции
    ('event', 'День открытых дверей',
     'Приглашаем познакомиться с клиникой: экскурсия по кабинетам, бесплатные консультации терапевта '
     'и измерение давления для всех гостей.', 7, None),
    ('event', 'Школа здорового сердца',
     'Кардиолог Андрей Петрович Васильев расскажет, как контролировать давление и что делать при '
     'первых симптомах. Вход свободный, нужна предварительная запись.', 14, None),
    ('event', 'Неделя детского здоровья',
     'Плановые осмотры для детей, консультации педиатра и офтальмолога. Для маленьких пациентов — '
     'игровая зона и подарки.', 21, None),
    ('promo', 'Скидка 20% на профессиональную чистку зубов',
     'Весь месяц профессиональная гигиена полости рта со скидкой 20%. Запишитесь к стоматологу онлайн.',
     -5, 30),
    ('promo', 'Комплексный осмотр «Здоровое сердце»',
     'ЭКГ, консультация кардиолога и общий анализ крови по специальной цене.', 0, 45),
    ('promo', 'Проверка зрения для школьников бесплатно',
     'Перед началом четверти проверяем зрение у детей до 14 лет бесплатно.', 3, 20),
    ('news', 'Новый график работы в праздничные дни',
     'В праздничные дни клиника работает с 9:00 до 15:00. Записаться можно на сайте в любое время.',
     None, None),
    ('news', 'В клинике открылся кабинет офтальмолога',
     'Теперь у нас принимает офтальмолог Павел Денисович Морозов. Запись открыта.', None, None),
    ('news', 'Онлайн-запись на приём',
     'Записаться к врачу, перенести или отменить приём теперь можно в личном кабинете на сайте.',
     None, None),
]

ALBUM = [
    ('Холл клиники', 'Светлый просторный холл на первом этаже.'),
    ('Регистратура', 'Здесь помогут записаться на приём и ответят на вопросы.'),
    ('Кабинет терапевта', 'Кабинет 101 — приём терапевта.'),
    ('Стоматологический кабинет', 'Современное оборудование для лечения зубов.'),
    ('Лаборатория', 'Сдать анализы можно с 8:00 без записи.'),
    ('Кабинет УЗИ', 'Ультразвуковая диагностика.'),
    ('Детская зона', 'Игровой уголок для маленьких пациентов.'),
    ('Зона ожидания', 'Удобные кресла, вода и свежая пресса.'),
    ('Наша команда', 'Врачи и сотрудники клиники «Здоровье».'),
]


# ---------------------------------------- РИСОВАНИЕ КАРТИНОК ----------------------------------------

def get_font(size):
    """Ищем шрифт с поддержкой кириллицы. Если не нашли - рисуем без текста."""
    for name in ['arial.ttf', 'C:/Windows/Fonts/arial.ttf', 'DejaVuSans.ttf',
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/Library/Fonts/Arial.ttf']:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return None


def draw_centered_text(draw, text, font, box_width, y, color):
    if font is None:
        return
    width = draw.textlength(text, font=font)
    draw.text(((box_width - width) / 2, y), text, font=font, fill=color)


def image_to_file(image, name):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return ContentFile(buffer.getvalue(), name=name)


def make_avatar(initials, color, name):
    """Квадратная аватарка врача с инициалами."""
    image = Image.new('RGB', (400, 400), color)
    draw = ImageDraw.Draw(image)
    draw.ellipse((110, 70, 290, 250), fill='#f4f5f2')
    draw.rounded_rectangle((60, 270, 340, 420), radius=90, fill='#f4f5f2')
    draw_centered_text(draw, initials, get_font(70), 400, 118, color)
    return image_to_file(image, name)


def make_picture(color, name, size=(800, 600)):
    """Заглушка для фото альбома или объявления: мягкий фон и медицинский крест.
    Настоящие фото администратор загружает через админку."""
    width, height = size
    image = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(image)
    cx, cy = width // 2, height // 2
    draw.rounded_rectangle((cx - 25, cy - 80, cx + 25, cy + 80), radius=8, fill='#f4f5f2')
    draw.rounded_rectangle((cx - 80, cy - 25, cx + 80, cy + 25), radius=8, fill='#f4f5f2')
    return image_to_file(image, name)


# ---------------------------------------- КОМАНДА ----------------------------------------

class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными данными'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Удалить старые демо-данные и создать заново')

    def handle(self, *args, **options):
        random.seed(42)  # одинаковые данные при каждом запуске

        if options['reset']:
            self.clear()
        elif Doctor.objects.exists():
            self.stdout.write(self.style.WARNING('Данные уже есть. Чтобы пересоздать: seed_demo --reset'))
            return

        call_command('create_roles')
        self.create_staff()
        patients = self.create_patients()
        doctors = self.create_doctors()
        self.create_appointments(patients, doctors)
        self.create_content()

        self.stdout.write(self.style.SUCCESS(f'Готово! Пароль всех демо-аккаунтов: {DEMO_PASSWORD}'))

    def clear(self):
        # сначала удаляем файлы картинок, потом сами записи
        for doctor in Doctor.objects.all():
            doctor.photo.delete(save=False)
        for post in Announcement.objects.all():
            post.image.delete(save=False)
        for photo in AlbumPhoto.objects.all():
            photo.image.delete(save=False)

        Review.objects.all().delete()
        Appointment.objects.all().delete()
        Doctor.objects.all().delete()
        Specialty.objects.all().delete()
        Announcement.objects.all().delete()
        AlbumPhoto.objects.all().delete()
        logins = [s[0] for s in STAFF] + [p[0] for p in PATIENTS]
        User.objects.filter(username__in=logins).delete()
        self.stdout.write('Старые демо-данные удалены')

    def create_staff(self):
        for username, first_name, last_name, group_name in STAFF:
            user, _ = User.objects.get_or_create(username=username)
            user.first_name, user.last_name = first_name, last_name
            user.email = f'{username}@clinic.local'
            user.is_staff = True
            user.is_superuser = group_name is None
            user.set_password(DEMO_PASSWORD)
            user.save()
            if group_name:
                user.groups.set([Group.objects.get(name=group_name)])
            self.stdout.write(f'  сотрудник {username} ({group_name or "суперпользователь"})')

    def create_patients(self):
        patients = []
        for username, first_name, last_name, phone, year in PATIENTS:
            user, _ = User.objects.get_or_create(username=username)
            user.first_name, user.last_name = first_name, last_name
            user.email = f'{username}@mail.local'
            user.set_password(DEMO_PASSWORD)
            user.save()
            PatientProfile.objects.update_or_create(
                user=user, defaults={'phone': phone, 'birth_date': date(year, 5, 14)},
            )
            patients.append(user)
        self.stdout.write(f'  пациентов: {len(patients)}')
        return patients

    def create_doctors(self):
        specialties = {name: Specialty.objects.create(name=name, description=text)
                       for name, text in SPECIALTIES.items()}

        doctors = []
        for i, (last, first, middle, spec, exp, cab, start, end, about) in enumerate(DOCTORS):
            doctor = Doctor.objects.create(
                last_name=last, first_name=first, middle_name=middle,
                specialty=specialties[spec], experience=exp, cabinet=cab,
                work_start=time(start), work_end=time(end), description=about,
            )
            color = SOFT_COLORS[i % len(SOFT_COLORS)]
            doctor.photo.save(f'doctor_{doctor.id}.png', make_avatar(first[0] + last[0], color, 'a.png'))
            doctors.append(doctor)
        self.stdout.write(f'  врачей: {len(doctors)}')
        return doctors

    def working_days(self, start, step, count):
        """count рабочих дней начиная от start в сторону step (-1 назад, +1 вперёд)."""
        days, day = [], start
        while len(days) < count:
            day += timedelta(days=step)
            if day.weekday() in settings.CLINIC_WORKING_DAYS:
                days.append(day)
        return days

    def book(self, patient, doctor, day, used):
        """Создаёт запись на первое время, когда свободны и врач, и пациент."""
        for slot in get_day_slots(doctor, day):
            doctor_key, patient_key = ('doctor', doctor.id, day, slot), ('patient', patient.id, day, slot)
            if doctor_key not in used and patient_key not in used:
                used.update([doctor_key, patient_key])
                return Appointment.objects.create(patient=patient, doctor=doctor, date=day, time=slot,
                                                  reason=random.choice(REASONS[doctor.specialty.name]))
        return None

    def create_appointments(self, patients, doctors):
        today = timezone.localdate()
        past_days = self.working_days(today, -1, 40)
        future_days = self.working_days(today, +1, 10)
        used = set()
        count = reviews = 0

        for patient in patients:
            # прошедшие приёмы - история посещений (самые свежие первыми)
            for i, day in enumerate(sorted(random.sample(past_days, 5), reverse=True)):
                appointment = self.book(patient, random.choice(doctors), day, used)
                if not appointment:
                    continue
                count += 1
                # у главного демо-пациента последний приём оставляем без оценки - чтобы показать форму
                if patient.username == 'patient' and i == 0:
                    continue
                rating, comment = random.choice(COMMENTS)
                Review.objects.create(appointment=appointment, rating=rating, comment=comment)
                reviews += 1

            # будущие приёмы
            for day in random.sample(future_days, 2):
                if self.book(patient, random.choice(doctors), day, used):
                    count += 1

        self.stdout.write(f'  записей на приём: {count}, оценок: {reviews}')

    def create_content(self):
        today = timezone.localdate()
        for i, (kind, title, text, start_shift, duration) in enumerate(ANNOUNCEMENTS):
            start = today + timedelta(days=start_shift) if start_shift is not None else None
            end = start + timedelta(days=duration) if duration else None
            post = Announcement.objects.create(kind=kind, title=title, text=text, date=start, end_date=end)
            color = SOFT_COLORS[(i + 3) % len(SOFT_COLORS)]
            post.image.save(f'post_{post.id}.png', make_picture(color, 'p.png', (800, 500)))

        # создаём с конца, чтобы в альбоме (новые сверху) первым был «Холл клиники»
        for i, (title, description) in reversed(list(enumerate(ALBUM))):
            photo = AlbumPhoto(title=title, description=description)
            photo.image.save(f'album_{i + 1}.png', make_picture(SOFT_COLORS[i % len(SOFT_COLORS)], 'a.png'))

        self.stdout.write(f'  объявлений: {len(ANNOUNCEMENTS)}, фото в альбоме: {len(ALBUM)}')
