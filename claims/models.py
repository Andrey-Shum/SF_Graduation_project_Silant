from django.conf import settings
from django.contrib import admin
from django.db import models
from django.utils import timezone

from machines.models import Machine
from references.models import Reference


class Claim(models.Model):
    """Рекламация по машине.

    Для одной машины может существовать несколько рекламаций.
    """

    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        related_name='claims',
        verbose_name='Машина'
    )
    failure_date = models.DateField(
        verbose_name='Дата отказа'
    )
    operating_hours = models.PositiveIntegerField(
        verbose_name='Наработка, моточасы'
    )
    failure_node = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='failure_claims',
        verbose_name='Узел отказа'
    )
    failure_description = models.TextField(
        verbose_name='Описание неисправности'
    )
    recovery_method = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='recovery_claims',
        verbose_name='Способ восстановления'
    )
    used_spare_parts = models.TextField(
        blank=True,
        verbose_name='Использованные запасные части'
    )
    recovery_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата восстановления'
    )
    service_company = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='claim_service_companies',
        verbose_name='Сервисная компания'
    )

    class Meta:
        ordering = ['-failure_date']
        verbose_name = 'Рекламация'
        verbose_name_plural = 'Рекламации'

    def __str__(self):
        return f'Рекламация {self.machine} от {self.failure_date}'

    @property
    @admin.display(description='Время простоя, дни')
    def downtime_days(self):
        """Время простоя машины в днях.

        Если ремонт завершён — разность между датой восстановления и датой
        отказа. Если ремонт ещё не завершён (recovery_date не указана) —
        разность между текущей локальной датой и датой отказа, то есть
        фактически продолжающийся простой.
        """
        end = self.recovery_date if self.recovery_date is not None else timezone.localdate()
        return (end - self.failure_date).days
