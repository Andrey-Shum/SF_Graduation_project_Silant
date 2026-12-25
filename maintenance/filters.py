import django_filters
from django.contrib.auth import get_user_model

from references.models import Reference
from .models import Maintenance

User = get_user_model()


class MaintenanceFilter(django_filters.FilterSet):
    """Фильтр таблицы технического обслуживания."""

    maintenance_type = django_filters.ModelChoiceFilter(
        queryset=Reference.objects.filter(entity='Вид ТО'),
        label='Вид ТО',
        empty_label='Все',
    )

    machine__factory_number = django_filters.CharFilter(
        field_name='machine__factory_number',
        lookup_expr='icontains',
        label='Зав. № машины',
    )

    service_company = django_filters.ModelChoiceFilter(
        queryset=User.objects.filter(profile__role='service'),
        field_name='service_company',
        label='Сервисная компания',
        empty_label='Все',
    )

    class Meta:
        model = Maintenance
        fields = [
            'maintenance_type',
            'machine__factory_number',
            'service_company',
        ]
        