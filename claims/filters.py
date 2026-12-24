import django_filters
from django.contrib.auth import get_user_model

from references.models import Reference
from .models import Claim

User = get_user_model()


class ClaimFilter(django_filters.FilterSet):
    """Фильтр таблицы рекламаций.

    Фильтрует по узлу отказа, способу восстановления,
    заводскому номеру машины и сервисной компании.
    """

    failure_node = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(entity='Узел отказа'),
        label='Узел отказа',
        empty_label='Все',
    )
    recovery_method = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(entity='Способ восстановления'),
        label='Способ восстановления',
        empty_label='Все',
    )
    # Фильтр по заводскому номеру машины (частичное совпадение).
    machine__factory_number = django_filters.CharFilter(
        field_name='machine__factory_number',
        lookup_expr='icontains',
        label='Зав. № машины',
    )
    # Фильтр по сервисной компании рекламации.
    service_company = django_filters.ModelChoiceFilter(
        queryset=User.objects.all(),
        label='Сервисная компания',
        empty_label='Все',
    )

    class Meta:
        model = Claim
        fields = [
            'failure_node',
            'recovery_method',
            'machine__factory_number',
            'service_company',
        ]
