from django.contrib import admin

from .models import Maintenance


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    """Административная панель технического обслуживания."""

    # Поля, отображаемые в таблице записей ТО.
    list_display = (
        'machine',
        'maintenance_type',
        'maintenance_date',
        'operating_hours',
        'order_number',
        'order_date',
        'service_organization',
        'service_company',
    )
    # Поля, по которым можно выполнять поиск.
    search_fields = (
        'machine__factory_number',
        'order_number',
        'service_organization__username',
        'service_company__username',
    )
    # Фильтрация по виду ТО, машине и дате проведения.
    list_filter = ('maintenance_type', 'machine', 'maintenance_date')
    # Подзагрузка связанных записей одним запросом.
    list_select_related = (
        'machine',
        'maintenance_type',
        'service_organization',
        'service_company',
    )
    # Подстановка связанных значений через поиск вместо выпадающих списков.
    autocomplete_fields = (
        'machine',
        'maintenance_type',
        'service_organization',
        'service_company',
    )
    # Быстрый переход по датам проведения ТО.
    date_hierarchy = 'maintenance_date'
