"""Вспомогательные функции и декораторы для разграничения доступа.

Роли пользователей хранятся в модели UserProfile: «Клиент»,
«Сервисная организация», «Менеджер». Профиль пользователю назначает
администратор через Django Admin.
"""
from functools import wraps

from django.core.exceptions import PermissionDenied

# Русские подписи ролей для интерфейса.
ROLE_LABELS = {
    'guest': 'Гость',
    'client': 'Клиент',
    'service': 'Сервисная организация',
    'manager': 'Менеджер',
    'authorized': 'Пользователь',
}


def get_user_role(user):
    """Возвращает код роли пользователя: guest, client, service или manager."""
    if not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'manager'
    profile = getattr(user, 'profile', None)
    if profile is not None:
        return profile.role
    return 'authorized'


def _user_role(user):
    """Возвращает код роли авторизованного пользователя либо None."""
    role = get_user_role(user)
    return None if role in ('guest', 'authorized') else role


def is_manager(user):
    """Проверяет, относится ли пользователь к роли «Менеджер»."""
    return user.is_authenticated and _user_role(user) == 'manager'


def is_service(user):
    """Проверяет, относится ли пользователь к роли «Сервисная организация»."""
    return user.is_authenticated and _user_role(user) == 'service'


def is_client(user):
    """Проверяет, относится ли пользователь к роли «Клиент»."""
    return user.is_authenticated and _user_role(user) == 'client'


def user_machines(user):
    """Возвращает выборку машин, доступных пользователю по его роли.

    Гость получает все машины (с ограниченным набором данных в шаблонах),
    менеджер — все машины, клиент — только закреплённые за ним,
    сервисная организация — только закреплённые за ней.
    """
    from machines.models import Machine

    if not user.is_authenticated:
        return Machine.objects.all()
    role = _user_role(user)
    if role == 'manager':
        return Machine.objects.all()
    if role == 'service':
        return Machine.objects.filter(service_company=user)
    if role == 'client':
        return Machine.objects.filter(client=user)
    return Machine.objects.none()


def machine_access_allowed(user, machine):
    """Проверяет доступ пользователя к конкретной машине."""
    if not user.is_authenticated:
        return True
    return user_machines(user).filter(pk=machine.pk).exists()


def can_view_records(user):
    """Проверяет право пользователя просматривать ТО и рекламации."""
    return user.is_authenticated and _user_role(user) is not None


def can_add_maintenance(user):
    """Проверяет право пользователя добавлять записи ТО."""
    return user.is_authenticated and _user_role(user) in (
        'client', 'service', 'manager',
    )


def can_add_claim(user):
    """Проверяет право пользователя добавлять рекламации."""
    return user.is_authenticated and _user_role(user) in ('service', 'manager')


def manager_required(view):
    """Декоратор: разрешает доступ к представлению только менеджерам."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_manager(request.user):
            raise PermissionDenied('Действие доступно только менеджеру.')
        return view(request, *args, **kwargs)
    return wrapper
