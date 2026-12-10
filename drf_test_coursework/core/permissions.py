"""
Общие классы прав доступа (permissions) для всего проекта.

Права сотрудников настраиваются через группы в админке
(см. команду: python manage.py create_roles).
API проверяет те же самые права, что и админка, поэтому у каждого
администратора одинаковый уровень доступа и там, и там.
"""
from django.utils.translation import gettext_lazy as _
from rest_framework import permissions


class StaffModelPermissions(permissions.DjangoModelPermissions):
    """
    Доступ только для сотрудников (is_staff), у которых есть права на модель.

    Обычный DjangoModelPermissions пускает на GET любого вошедшего пользователя,
    а здесь даже для просмотра нужно право view_<модель>.
    Используется для списка пациентов, который не должен видеть никто, кроме персонала.
    """
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_staff):
            return False
        return super().has_permission(request, view)


class IsOwnerOrStaff(permissions.BasePermission):
    """
    Пациент работает только со своими объектами (записями, отзывами).
    Сотрудник может работать с чужими объектами, если у него есть право на это действие.

    У модели должно быть свойство owner - пользователь, которому принадлежит объект.
    """
    message = _('Это не ваша запись или у вас нет прав на это действие.')

    # какое право нужно сотруднику для каждого метода
    staff_actions = {
        'GET': 'view', 'HEAD': 'view', 'OPTIONS': 'view',
        'PUT': 'change', 'PATCH': 'change',
        'DELETE': 'delete',
    }

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        # владелец может всё со своим объектом (доп. проверки - во view)
        if obj.owner == request.user:
            return True

        # сотрудник с правом на действие, например appointments.delete_appointment
        action = self.staff_actions.get(request.method)
        if request.user.is_staff and action:
            perm = f'{obj._meta.app_label}.{action}_{obj._meta.model_name}'
            return request.user.has_perm(perm)
        return False


def user_can(user, perm):
    """Короткая проверка: сотрудник ли это и есть ли у него право perm."""
    return bool(user and user.is_authenticated and user.is_staff and user.has_perm(perm))
