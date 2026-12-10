"""
Создание групп администраторов с разным уровнем доступа.

Запуск:  python manage.py create_roles

Группы (от меньших прав к большим):
    Контент-менеджер       - только сайт: доска объявлений и альбом
    Регистратура           - пациенты и записи на приём, просмотр оценок
    Старший администратор  - врачи, специальности, сайт, модерация отзывов
    + суперпользователь (createsuperuser) - может всё

Эти же права проверяются и в API (DjangoModelPermissions, StaffModelPermissions),
поэтому сотрудник видит одинаковый набор возможностей в админке и через API.
"""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

ALL = ['view', 'add', 'change', 'delete']

ROLES = {
    'Контент-менеджер': {
        'content.announcement': ALL,
        'content.albumphoto': ALL,
    },
    'Регистратура': {
        'accounts.patientprofile': ['view', 'change'],
        'appointments.appointment': ALL,
        'appointments.review': ['view'],
        'doctors.doctor': ['view'],
        'doctors.specialty': ['view'],
    },
    'Старший администратор': {
        'doctors.doctor': ALL,
        'doctors.specialty': ALL,
        'content.announcement': ALL,
        'content.albumphoto': ALL,
        'accounts.patientprofile': ['view'],
        'appointments.appointment': ['view'],
        'appointments.review': ['view', 'delete'],
    },
}


class Command(BaseCommand):
    help = 'Создаёт группы администраторов с разными правами'

    def handle(self, *args, **options):
        for group_name, models in ROLES.items():
            group, created = Group.objects.get_or_create(name=group_name)

            permissions = []
            for model_path, actions in models.items():
                app_label, model_name = model_path.split('.')
                for action in actions:
                    permissions.append(Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=f'{action}_{model_name}',
                    ))

            # set() заменяет старый набор прав новым - команду можно запускать повторно
            group.permissions.set(permissions)

            if options['verbosity'] > 0:
                status = 'создана' if created else 'обновлена'
                self.stdout.write(self.style.SUCCESS(f'Группа «{group_name}» {status}: {len(permissions)} прав'))
