import django_filters
from django.contrib.auth import get_user_model

from references.models import Reference
from .models import Maintenance

User = get_user_model()


class MaintenanceFilter(django_filters.FilterSet):
    """Фильтр таблицы технического обслуживания.

    Фильтрует по виду ТО, заводскому номеру машины и сервисной компании.
    """

    maintenance_type = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(entity='Вид ТО'),
        label='Вид ТО',
        empty_label='Все',
    )
    # Фильтр по заводскому номеру машины (частичное совпадение).
    machine__factory_number = django_filters.CharFilter(
        field_name='machine__factory_number',
        lookup_expr='icontains',
        label='Зав. № машины',
    )
    # Фильтр по сервисной компании, закреплённой за машиной.
    machine__service_company = django_filters.ModelChoiceFilter(
        queryset=User.objects.all(),
        label='Сервисная компания',
        empty_label='Все',
        field_name='machine__service_company',
    )

    class Meta:
        model = Maintenance
        fields = ['maintenance_type', 'machine__factory_number', 'machine__service_company']
