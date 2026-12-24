from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Административная панель профилей пользователей."""

    # Поля, отображаемые в таблице профилей.
    list_display = ('user', 'role', 'company_name')
    # Поля, по которым можно выполнять поиск.
    search_fields = ('user__username', 'user__email', 'company_name')
    # Фильтрация по роли пользователя.
    list_filter = ('role',)
    # Подзагрузка связанного пользователя одним запросом.
    list_select_related = ('user',)
    # Подстановка пользователя через поиск вместо выпадающего списка.
    autocomplete_fields = ('user',)
