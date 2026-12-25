import django_filters
from django.contrib.auth import get_user_model

from references.models import Reference
from .models import Claim

User = get_user_model()


class ClaimFilter(django_filters.FilterSet):
    """Фильтр таблицы рекламаций."""

    # Фильтрация по узлу отказа из соответствующего справочника.
    failure_node = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(entity='Узел отказа'),
        label='Узел отказа',
        empty_label='Все',
    )

    # Фильтрация по способу восстановления.
    recovery_method = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(
            entity='Способ восстановления'
        ),
        label='Способ восстановления',
        empty_label='Все',
    )

    # Поиск рекламаций по заводскому номеру машины.
    machine__factory_number = django_filters.CharFilter(
        field_name='machine__factory_number',
        lookup_expr='icontains',
        label='Зав. № машины',
    )

    # В списке выбора отображаются только пользователи
    # с ролью «Сервисная организация».
    service_company = django_filters.ModelChoiceFilter(
        queryset=User.objects.filter(profile__role='service'),
        label='Сервисная компания',
        empty_label='Все',
    )

    class Meta:
        model = Claim
        # Поля, доступные для фильтрации в таблице рекламаций.
        fields = [
            'failure_node',
            'recovery_method',
            'machine__factory_number',
            'service_company',
        ]
