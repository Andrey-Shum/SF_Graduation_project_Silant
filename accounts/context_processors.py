from .permissions import ROLE_LABELS, get_user_role


def user_role(request):
    """Добавляет в контекст шаблонов код и русскую подпись роли пользователя."""
    role = get_user_role(request.user)
    return {
        'user_role': role,
        'user_role_label': ROLE_LABELS[role],
    }
