"""Тесты приложения references: модель Reference."""
from django.db import IntegrityError
from django.test import TestCase

from references.models import Reference


class ReferenceModelTestCase(TestCase):
    """Проверка модели Reference и её ограничений."""

    def test_create_reference(self):
        """Справочник создаётся с полями entity, name, description."""
        ref = Reference.objects.create(
            entity='Модель техники',
            name='Аппарель',
            description='Основная модель погрузчика',
        )
        self.assertEqual(ref.entity, 'Модель техники')
        self.assertEqual(ref.name, 'Аппарель')
        self.assertEqual(ref.description, 'Основная модель погрузчика')

    def test_str_representation(self):
        """__str__ возвращает строку вида «Сущность: Значение»."""
        ref = Reference.objects.create(entity='Вид ТО', name='ТО-1')
        self.assertEqual(str(ref), 'Вид ТО: ТО-1')

    def test_description_optional(self):
        """Поле description не обязательно."""
        ref = Reference.objects.create(
            entity='Узел отказа', name='Двигатель')
        self.assertEqual(ref.description, '')

    def test_unique_constraint(self):
        """Нельзя создать два значения с одинаковыми entity и name."""
        Reference.objects.create(entity='Способ восстановления', name='Замена')
        with self.assertRaises(IntegrityError):
            Reference.objects.create(
                entity='Способ восстановления', name='Замена')

    def test_same_name_different_entity(self):
        """Одно и то же name допустимо в разных entity."""
        Reference.objects.create(entity='Категория А', name='Значение')
        ref2 = Reference.objects.create(entity='Категория Б', name='Значение')
        self.assertIsNotNone(ref2.pk)

    def test_ordering(self):
        """Справочники упорядочены сначала по entity, затем по name."""
        Reference.objects.create(entity='Б-сущность', name='Б-имя')
        Reference.objects.create(entity='А-сущность', name='А-имя')
        Reference.objects.create(entity='А-сущность', name='Б-имя')
        qs = list(Reference.objects.all())
        self.assertEqual(qs[0].entity, 'А-сущность')
        self.assertEqual(qs[0].name, 'А-имя')
        self.assertEqual(qs[1].entity, 'А-сущность')
        self.assertEqual(qs[1].name, 'Б-имя')
