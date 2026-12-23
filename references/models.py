from django.db import models


class Reference(models.Model):
    """Универсальный справочник значений.

    Хранит записи вида «сущность — значение»: название сущности задаёт
    категорию справочника (например, «Модель техники»), название значения —
    конкретный элемент этой категории.
    """

    entity = models.CharField(
        max_length=128,
        verbose_name='Название сущности'
    )
    name = models.CharField(
        max_length=128,
        verbose_name='Название значения'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )

    class Meta:
        ordering = ['entity', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['entity', 'name'],
                name='unique_reference_entity_name',
            ),
        ]
        verbose_name = 'Значение справочника'
        verbose_name_plural = 'Справочники'

    def __str__(self):
        return f'{self.entity}: {self.name}'
