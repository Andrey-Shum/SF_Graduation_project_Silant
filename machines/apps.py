from django.apps import AppConfig


class MachinesConfig(AppConfig):
    """Конфигурация приложения машин."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'machines'
    verbose_name = 'Машины'
