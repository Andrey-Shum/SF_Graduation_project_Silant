from django.contrib import admin

from .models import Reference


@admin.register(Reference)
class ReferenceAdmin(admin.ModelAdmin):
    """Административная панель справочных значений."""

    # Поля, отображаемые в таблице справочника.
    list_display = ('entity', 'name', 'description')
    # Поля, по которым можно выполнять поиск.
    search_fields = ('entity', 'name', 'description')
    # Фильтрация по категориям справочника.
    list_filter = ('entity',)
