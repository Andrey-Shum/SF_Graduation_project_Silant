from django.apps import AppConfig


class MaintenanceConfig(AppConfig):
    """Конфигурация приложения технического обслуживания."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'maintenance'
    verbose_name = 'Техническое обслуживание'
