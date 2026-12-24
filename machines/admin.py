from django.contrib import admin

from .models import Machine


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    """Административная панель машин."""

    # Поля, отображаемые в таблице машин.
    list_display = (
        'factory_number',
        'technique_model',
        'engine_model',
        'engine_number',
        'transmission_model',
        'drive_axle_model',
        'steering_axle_model',
        'shipment_date',
        'client',
        'service_company',
    )
    # Поля, по которым можно выполнять поиск.
    search_fields = (
        'factory_number',
        'engine_number',
        'transmission_number',
        'drive_axle_number',
        'steering_axle_number',
        'supply_contract_number',
        'consignee',
        'operation_address',
        'client__username',
        'service_company__username',
    )
    # Фильтрация по модели техники, клиенту и сервисной организации.
    list_filter = ('technique_model', 'client', 'service_company')
    # Подзагрузка связанных записей одним запросом.
    list_select_related = (
        'technique_model',
        'engine_model',
        'transmission_model',
        'drive_axle_model',
        'steering_axle_model',
        'client',
        'service_company',
    )
    # Подстановка связанных значений через поиск вместо выпадающих списков.
    autocomplete_fields = (
        'technique_model',
        'engine_model',
        'transmission_model',
        'drive_axle_model',
        'steering_axle_model',
        'client',
        'service_company',
    )
    # Группировка полей формы редактирования машины.
    fieldsets = (
        ('Общие данные', {
            'fields': ('factory_number', 'technique_model'),
        }),
        ('Двигатель', {
            'fields': ('engine_model', 'engine_number'),
        }),
        ('Трансмиссия', {
            'fields': ('transmission_model', 'transmission_number'),
        }),
        ('Мосты', {
            'fields': (
                'drive_axle_model',
                'drive_axle_number',
                'steering_axle_model',
                'steering_axle_number',
            ),
        }),
        ('Договор поставки и отгрузка', {
            'fields': (
                'supply_contract_number',
                'supply_contract_date',
                'shipment_date',
                'consignee',
            ),
        }),
        ('Эксплуатация', {
            'fields': (
                'operation_address',
                'equipment',
                'client',
                'service_company',
            ),
        }),
    )
