from django.conf import settings
from django.db import models

from references.models import Reference


class Machine(models.Model):
    """Машина (вилочный погрузчик).

    Хранит паспортные данные машины, данные договора поставки и
    сведения о клиенте и сервисной организации.
    """

    factory_number = models.CharField(
        max_length=64,
        unique=True,
        verbose_name='Заводской номер'
    )
    technique_model = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='machines',
        verbose_name='Модель техники'
    )
    engine_model = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='machines_engine',
        verbose_name='Модель двигателя'
    )
    engine_number = models.CharField(
        max_length=64,
        verbose_name='Номер двигателя'
    )
    transmission_model = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='machines_transmission',
        verbose_name='Модель трансмиссии'
    )
    transmission_number = models.CharField(
        max_length=64,
        verbose_name='Номер трансмиссии'
    )
    drive_axle_model = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='machines_drive_axle',
        verbose_name='Модель ведущего моста'
    )
    drive_axle_number = models.CharField(
        max_length=64,
        verbose_name='Номер ведущего моста'
    )
    steering_axle_model = models.ForeignKey(
        Reference,
        on_delete=models.PROTECT,
        related_name='machines_steering_axle',
        verbose_name='Модель управляемого моста'
    )
    steering_axle_number = models.CharField(
        max_length=64,
        verbose_name='Номер управляемого моста'
    )
    supply_contract_number = models.CharField(
        max_length=64,
        verbose_name='Номер договора поставки'
    )
    supply_contract_date = models.DateField(
        verbose_name='Дата договора поставки'
    )
    shipment_date = models.DateField(
        verbose_name='Дата отгрузки'
    )
    consignee = models.CharField(
        max_length=192,
        verbose_name='Грузополучатель'
    )
    operation_address = models.CharField(
        max_length=256,
        verbose_name='Адрес эксплуатации'
    )
    equipment = models.TextField(
        blank=True,
        verbose_name='Комплектация'
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='client_machines',
        verbose_name='Клиент'
    )
    service_company = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='service_machines',
        verbose_name='Сервисная организация'
    )

    class Meta:
        ordering = ['factory_number']
        verbose_name = 'Машина'
        verbose_name_plural = 'Машины'

    def __str__(self):
        return self.factory_number
