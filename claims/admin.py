from django.contrib import admin

from .models import Claim


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    """Административная панель рекламаций."""

    # Поля, отображаемые в таблице рекламаций.
    list_display = (
        'machine',
        'failure_date',
        'operating_hours',
        'failure_node',
        'failure_description_short',
        'recovery_method',
        'recovery_date',
        'downtime_days',
    )
    # Поля, по которым можно выполнять поиск.
    search_fields = (
        'machine__factory_number',
        'failure_description',
        'used_spare_parts',
    )
    # Фильтрация по узлу отказа и способу восстановления.
    list_filter = ('failure_node', 'recovery_method')
    # Подзагрузка связанных записей одним запросом.
    list_select_related = ('machine', 'failure_node', 'recovery_method')
    # Подстановка связанных значений через поиск вместо выпадающих списков.
    autocomplete_fields = ('machine', 'failure_node', 'recovery_method')
    # Быстрый переход по датам отказа.
    date_hierarchy = 'failure_date'

    @admin.display(description='Описание неисправности')
    def failure_description_short(self, obj):
        """Сокращённое описание неисправности для таблицы записей."""
        if len(obj.failure_description) > 80:
            return f'{obj.failure_description[:80]}…'
        return obj.failure_description
