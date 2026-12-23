from django.apps import AppConfig


class ClaimsConfig(AppConfig):
    """Конфигурация приложения рекламаций."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'claims'
    verbose_name = 'Рекламации'
