from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    """Профиль пользователя.

    Расширяет данные стандартного пользователя Django ролью
    («Клиент», «Сервисная организация», «Менеджер»).
    """

    ROLES = [
        ('client', 'Клиент'),
        ('service', 'Сервисная организация'),
        ('manager', 'Менеджер'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Пользователь'
    )
    role = models.CharField(
        max_length=32,
        choices=ROLES,
        default='client',
        verbose_name='Роль'
    )
    company_name = models.CharField(
        max_length=192,
        blank=True,
        verbose_name='Название организации'
    )

    class Meta:
        ordering = ['user__username']
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f'{self.user} — {self.get_role_display()}'
