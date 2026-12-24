from django.conf import settings
from django.db import models

from machines.models import Machine
from references.models import Reference


class Maintenance(models.Model):
    """Техническое обслуживание машины.

    Для одной машины может существовать несколько записей ТО.
    """

    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        related_name='maintenance',
        verbose_name='Машина'
    )
    maintenance_type = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='maintenance_records',
        verbose_name='Вид ТО'
    )
    maintenance_date = models.DateField(
        verbose_name='Дата проведения ТО'
    )
    operating_hours = models.PositiveIntegerField(
        verbose_name='Наработка, моточасы'
    )
    order_number = models.CharField(
        max_length=64,
        verbose_name='Номер заказ-наряда'
    )
    order_date = models.DateField(
        verbose_name='Дата заказ-наряда'
    )
    service_organization = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='maintained_machines',
        verbose_name='Организация, проводившая ТО'
    )
    service_company = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='maintenance_service_companies',
        verbose_name='Сервисная компания'
    )

    class Meta:
        ordering = ['-maintenance_date']
        verbose_name = 'Техническое обслуживание'
        verbose_name_plural = 'Техническое обслуживание'

    def __str__(self):
        return f'ТО {self.machine} от {self.maintenance_date}'
