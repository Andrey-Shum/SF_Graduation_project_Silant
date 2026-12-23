from django.apps import AppConfig


class ReferencesConfig(AppConfig):
    """Конфигурация приложения справочников."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'references'
    verbose_name = 'Справочники'
