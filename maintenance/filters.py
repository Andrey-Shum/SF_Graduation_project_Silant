import django_filters
from django.contrib.auth import get_user_model

from references.models import Reference
from .models import Maintenance

User = get_user_model()


class MaintenanceFilter(django_filters.FilterSet):
    """Фильтр таблицы технического обслуживания.

    Фильтрует по виду ТО и сервисной компании машины.
    """

    maintenance_type = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(entity='Вид ТО'),
        label='Вид ТО',
        empty_label='Все',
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
        fields = ['maintenance_type', 'machine__service_company']
