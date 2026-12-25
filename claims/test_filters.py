"""Тесты фильтрации рекламаций и ограничения доступа к записям."""

import datetime

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import UserProfile
from claims.models import Claim
from references.models import Reference
from machines.models import Machine


class ClaimFilterTestCase(TestCase):
    """Проверка фильтров рекламаций."""

    def setUp(self):
        """Создаёт пользователей, машины и тестовые рекламации."""

        # Создаём пользователей с разными ролями.
        self.client_user = self._create_user(
            'filter_client',
            'client',
        )
        self.other_client = self._create_user(
            'filter_other_client',
            'client',
        )

        self.service = self._create_user(
            'filter_service',
            'service',
        )
        self.other_service = self._create_user(
            'filter_other_service',
            'service',
        )

        self.manager = self._create_user(
            'filter_manager',
            'manager',
        )

        # Создаём справочники для тестовых рекламаций.
        self.node_engine = self._create_reference(
            'Узел отказа',
            'Двигатель',
        )
        self.node_hydraulic = self._create_reference(
            'Узел отказа',
            'Гидравлика',
        )

        self.method_replace = self._create_reference(
            'Способ восстановления',
            'Замена',
        )
        self.method_repair = self._create_reference(
            'Способ восстановления',
            'Ремонт',
        )

        # Создаём справочники моделей машины и её агрегатов.
        self.technique = self._create_reference(
            'Модель техники',
            'Погрузчик',
        )
        self.engine = self._create_reference(
            'Модель двигателя',
            'Д-245',
        )
        self.transmission = self._create_reference(
            'Модель трансмиссии',
            'Т-150',
        )
        self.drive_axle = self._create_reference(
            'Модель ведущего моста',
            'ВМ-1',
        )
        self.steering_axle = self._create_reference(
            'Модель управляемого моста',
            'УМ-1',
        )

        # Создаём машину клиента и машину другого клиента.
        self.machine_own = self._create_machine(
            'FILTER-100',
            self.client_user,
            self.service,
        )
        self.machine_other = self._create_machine(
            'FILTER-200',
            self.other_client,
            self.other_service,
        )

        # Две рекламации принадлежат машине текущего клиента.
        self.claim_engine = self._create_claim(
            self.machine_own,
            self.node_engine,
            self.method_replace,
            self.service,
            'Неисправность двигателя',
            datetime.date(2024, 5, 1),
        )

        self.claim_hydraulic = self._create_claim(
            self.machine_own,
            self.node_hydraulic,
            self.method_repair,
            self.service,
            'Неисправность гидравлики',
            datetime.date(2024, 6, 1),
        )

        # Эта рекламация принадлежит другой машине и другому клиенту.
        self.claim_other = self._create_claim(
            self.machine_other,
            self.node_engine,
            self.method_repair,
            self.other_service,
            'Чужая рекламация',
            datetime.date(2024, 7, 1),
        )

    def _create_user(self, username, role):
        """Создаёт пользователя с указанной ролью."""

        user = User.objects.create_user(
            username=username,
            password='test-password',
        )

        # Создаём профиль пользователя с названием организации.
        UserProfile.objects.create(
            user=user,
            role=role,
            company_name=f'Организация {username}',
        )
        return user

    def _create_reference(self, entity, name):
        """Создаёт значение справочника."""

        return Reference.objects.create(
            entity=entity,
            name=name,
        )

    def _create_machine(self, factory_number, client, service):
        """Создаёт тестовую машину."""

        return Machine.objects.create(
            factory_number=factory_number,
            technique_model=self.technique,
            engine_model=self.engine,
            engine_number=f'ДВ-{factory_number}',
            transmission_model=self.transmission,
            transmission_number=f'ТР-{factory_number}',
            drive_axle_model=self.drive_axle,
            drive_axle_number=f'ВМ-{factory_number}',
            steering_axle_model=self.steering_axle,
            steering_axle_number=f'УМ-{factory_number}',
            supply_contract_number=f'ДП-{factory_number}',
            supply_contract_date=datetime.date(2024, 1, 1),
            shipment_date=datetime.date(2024, 3, 1),
            consignee='ООО Получатель',
            operation_address='г. Чебоксары',
            equipment='Стандартная',
            client=client,
            service_company=service,
        )

    def _create_claim(
        self,
        machine,
        failure_node,
        recovery_method,
        service_company,
        description,
        failure_date,
    ):
        """Создаёт тестовую рекламацию."""

        return Claim.objects.create(
            machine=machine,
            failure_date=failure_date,
            operating_hours=500,
            failure_node=failure_node,
            failure_description=description,
            recovery_method=recovery_method,
            used_spare_parts='',
            recovery_date=None,
            service_company=service_company,
        )

    def _get_claim_descriptions(self, response):
        """Возвращает описания рекламаций из ответа списка."""

        return {
            claim.failure_description
            for claim in response.context['claim_list']
        }

    def test_filter_by_factory_number(self):
        """Проверяет фильтрацию по заводскому номеру машины."""

        # Менеджер имеет доступ ко всем машинам и рекламациям.
        self.client.login(
            username='filter_manager',
            password='test-password',
        )

        response = self.client.get(
            '/claims/',
            {'machine__factory_number': 'FILTER-100'},
        )

        self.assertEqual(response.status_code, 200)

        descriptions = self._get_claim_descriptions(response)

        # Должны остаться только рекламации машины FILTER-100.
        self.assertIn('Неисправность двигателя', descriptions)
        self.assertIn('Неисправность гидравлики', descriptions)
        self.assertNotIn('Чужая рекламация', descriptions)

    def test_filter_by_failure_node(self):
        """Проверяет фильтрацию по узлу отказа."""

        self.client.login(
            username='filter_manager',
            password='test-password',
        )

        response = self.client.get(
            '/claims/',
            {'failure_node': self.node_engine.pk},
        )

        self.assertEqual(response.status_code, 200)

        descriptions = self._get_claim_descriptions(response)

        # В результате должны быть рекламации с узлом «Двигатель».
        self.assertIn('Неисправность двигателя', descriptions)
        self.assertIn('Чужая рекламация', descriptions)
        self.assertNotIn('Неисправность гидравлики', descriptions)

    def test_filter_by_recovery_method(self):
        """Проверяет фильтрацию по способу восстановления."""

        self.client.login(
            username='filter_manager',
            password='test-password',
        )

        response = self.client.get(
            '/claims/',
            {'recovery_method': self.method_replace.pk},
        )

        self.assertEqual(response.status_code, 200)

        descriptions = self._get_claim_descriptions(response)

        # Должна остаться только рекламация со способом «Замена».
        self.assertEqual(
            descriptions,
            {'Неисправность двигателя'},
        )

    def test_filter_by_service_company(self):
        """Проверяет фильтрацию по сервисной компании."""

        self.client.login(
            username='filter_manager',
            password='test-password',
        )

        response = self.client.get(
            '/claims/',
            {'service_company': self.service.pk},
        )

        self.assertEqual(response.status_code, 200)

        descriptions = self._get_claim_descriptions(response)

        # В результате должны быть рекламации выбранной организации.
        self.assertEqual(
            descriptions,
            {
                'Неисправность двигателя',
                'Неисправность гидравлики',
            },
        )

    def test_service_company_filter_contains_only_service_users(self):
        """Проверяет, что в фильтре доступны только сервисные организации."""

        from claims.filters import ClaimFilter

        filter_form = ClaimFilter().form

        # Получаем пользователей, доступных в поле фильтра.
        allowed_users = filter_form.fields[
            'service_company'
        ].queryset

        allowed_ids = set(
            allowed_users.values_list('pk', flat=True)
        )

        # Сервисные организации должны присутствовать.
        self.assertIn(self.service.pk, allowed_ids)
        self.assertIn(self.other_service.pk, allowed_ids)

        # Клиенты и менеджеры не должны присутствовать.
        self.assertNotIn(self.client_user.pk, allowed_ids)
        self.assertNotIn(self.manager.pk, allowed_ids)

    def test_client_cannot_see_other_claims_through_filters(self):
        """Проверяет защиту рекламаций клиента при использовании фильтров."""

        self.client.login(
            username='filter_client',
            password='test-password',
        )

        # Клиент пытается получить рекламацию другой машины
        # через подстановку чужого заводского номера и организации.
        response = self.client.get(
            '/claims/',
            {
                'machine__factory_number': 'FILTER-200',
                'service_company': self.other_service.pk,
            },
        )

        self.assertEqual(response.status_code, 200)

        descriptions = self._get_claim_descriptions(response)

        # Чужие записи не должны появиться в результатах.
        self.assertEqual(descriptions, set())

    def test_service_cannot_see_other_claims_through_filters(self):
        """Проверяет защиту записей сервисной организации от чужих фильтров."""

        self.client.login(
            username='filter_service',
            password='test-password',
        )

        # Сервисная организация пытается запросить рекламацию,
        # относящуюся к другой сервисной организации.
        response = self.client.get(
            '/claims/',
            {
                'machine__factory_number': 'FILTER-200',
                'service_company': self.other_service.pk,
            },
        )

        self.assertEqual(response.status_code, 200)

        descriptions = self._get_claim_descriptions(response)

        # Чужие записи не должны попасть в результат.
        self.assertEqual(descriptions, set())
