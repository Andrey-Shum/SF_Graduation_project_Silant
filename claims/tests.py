"""Тесты приложения claims: модель Claim, CRUD, права доступа."""
import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from claims.models import Claim
from machines.models import Machine
from maintenance.models import Maintenance
from references.models import Reference


# ---------------------------------------------------------------------------
# 1. Модель Claim
# ---------------------------------------------------------------------------

def _make_base_refs(prefix=''):
    """Создаёт минимальный набор справочников для тестов Claim."""
    def r(entity, name):
        return Reference.objects.create(entity=entity, name=prefix + name)
    return {
        'tech': r('Модель техники', 'Аппарель'),
        'engine': r('Модель двигателя', 'Д-245'),
        'transmission': r('Модель трансмиссии', 'T-090'),
        'drive': r('Модель ведущего моста', 'МВ-45'),
        'steer': r('Модель управляемого моста', 'МУ-45'),
        'node': r('Узел отказа', 'Двигатель'),
        'method': r('Способ восстановления', 'Замена'),
    }


def _make_machine(factory, refs, client, service):
    """Создаёт тестовую машину."""
    return Machine.objects.create(
        factory_number=factory,
        technique_model=refs['tech'],
        engine_model=refs['engine'],
        engine_number='ДВ-' + factory,
        transmission_model=refs['transmission'],
        transmission_number='ТР-' + factory,
        drive_axle_model=refs['drive'],
        drive_axle_number='МВ-' + factory,
        steering_axle_model=refs['steer'],
        steering_axle_number='МУ-' + factory,
        supply_contract_number='ДП-' + factory,
        supply_contract_date=datetime.date(2024, 1, 1),
        shipment_date=datetime.date(2024, 3, 5),
        consignee='ООО Груз',
        operation_address='г. Москва',
        equipment='',
        client=client,
        service_company=service,
    )


class ClaimModelTestCase(TestCase):
    """Проверка модели Claim: создание, поля, downtime_days, CASCADE."""

    def setUp(self):
        """Создаёт справочники, пользователей и машину."""
        self.refs = _make_base_refs('cm_')
        self.manager = User.objects.create_user('cm_mgr', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')
        self.service = User.objects.create_user('cm_svc', password='x')
        UserProfile.objects.create(user=self.service, role='service')
        self.machine = _make_machine('CM-001', self.refs, self.manager, self.service)

    def _claim(self, **kwargs):
        """Создаёт рекламацию с обязательным service_company по умолчанию."""
        defaults = dict(
            machine=self.machine,
            failure_date=datetime.date(2024, 5, 1),
            operating_hours=500,
            failure_node=self.refs['node'],
            failure_description='Не запускается двигатель',
            recovery_method=self.refs['method'],
            service_company=self.service,
        )
        defaults.update(kwargs)
        return Claim.objects.create(**defaults)

    def test_create_claim(self):
        """Рекламация сохраняется с корректными полями."""
        claim = self._claim(
            used_spare_parts='Прокладка головки блока',
            recovery_date=datetime.date(2024, 5, 4),
        )
        self.assertEqual(claim.machine, self.machine)
        self.assertEqual(claim.operating_hours, 500)
        self.assertEqual(claim.failure_description, 'Не запускается двигатель')

    def test_str_representation(self):
        """__str__ содержит слово «Рекламация», заводской номер и дату."""
        claim = self._claim(recovery_date=datetime.date(2024, 5, 4))
        self.assertIn('Рекламация', str(claim))
        self.assertIn('CM-001', str(claim))

    def test_downtime_days_with_recovery(self):
        """downtime_days корректно считает дни простоя при наличии даты восстановления."""
        claim = self._claim(
            failure_description='Д',
            recovery_date=datetime.date(2024, 5, 11),
        )
        self.assertEqual(claim.downtime_days, 10)

    def test_downtime_days_zero(self):
        """downtime_days равен 0, если ремонт завершён в тот же день."""
        claim = self._claim(
            failure_description='Д',
            recovery_date=datetime.date(2024, 5, 1),
        )
        self.assertEqual(claim.downtime_days, 0)

    def test_downtime_days_without_recovery(self):
        """downtime_days возвращает число дней с даты отказа до сегодня, если ремонт не завершён."""
        from django.utils import timezone
        failure = datetime.date(2024, 6, 1)
        claim = self._claim(
            failure_date=failure,
            operating_hours=600,
            failure_description='Не завершён',
            recovery_date=None,
        )
        # Ожидаем: (сегодня - дата отказа).days — не отрицательный,
        # и совпадает с тем, что вычислит сам property.
        expected = (timezone.localdate() - failure).days
        self.assertEqual(claim.downtime_days, expected)
        self.assertGreaterEqual(claim.downtime_days, 0)

    def test_used_spare_parts_optional(self):
        """Поле used_spare_parts может быть пустым."""
        claim = self._claim(
            failure_date=datetime.date(2024, 7, 1),
            operating_hours=700,
            failure_description='Д',
            used_spare_parts='',
        )
        self.assertEqual(claim.used_spare_parts, '')

    def test_cascade_delete_with_machine(self):
        """Удаление машины удаляет связанные рекламации (CASCADE)."""
        claim = self._claim()
        claim_pk = claim.pk
        self.machine.delete()
        self.assertFalse(Claim.objects.filter(pk=claim_pk).exists())

    def test_ordering_by_failure_date_desc(self):
        """Рекламации сортируются по дате отказа от новых к старым."""
        for day in [1, 10, 20]:
            self._claim(
                failure_date=datetime.date(2024, 8, day),
                operating_hours=100 + day,
                failure_description=f'Д {day}',
            )
        dates = list(
            Claim.objects.filter(
                machine=self.machine
            ).values_list('failure_date', flat=True)
        )
        self.assertEqual(dates, sorted(dates, reverse=True))


class ClaimAccessTestCase(TestCase):
    """Проверка прав доступа к разделам ТО и рекламаций."""

    def setUp(self):
        """Создаёт тестовые справочники, пользователей и машины."""
        def ref(entity, name):
            return Reference.objects.create(entity=entity, name=name)

        self.refs = {
            'technique': ref('Модель техники', 'Аппарель'),
            'engine': ref('Модель двигателя', 'Д-245'),
            'transmission': ref('Модель трансмиссии', 'T-090'),
            'drive': ref('Модель ведущего моста', 'МВ-45'),
            'steer': ref('Модель управляемого моста', 'МУ-45'),
            'mto': ref('Вид ТО', 'ТО-0'),
            'node': ref('Узел отказа', 'Двигатель'),
            'method': ref('Способ восстановления', 'Замена'),
        }

        def make_user(username, role=None):
            user = User.objects.create_user(username, password='x')
            if role:
                UserProfile.objects.create(user=user, role=role)
            return user

        self.manager = make_user('t_manager', 'manager')
        self.client_user = make_user('t_client', 'client')
        self.service = make_user('t_service', 'service')

        def make_machine(factory, client_pk, service_pk):
            r = self.refs
            return Machine.objects.create(
                factory_number=factory,
                technique_model=r['technique'], engine_model=r['engine'],
                engine_number='ДВ-'+factory, transmission_model=r['transmission'],
                transmission_number='ТР-'+factory, drive_axle_model=r['drive'],
                drive_axle_number='МВ-'+factory, steering_axle_model=r['steer'],
                steering_axle_number='МУ-'+factory, supply_contract_number='ДП-'+factory,
                supply_contract_date=datetime.date(2024, 1, 10),
                shipment_date=datetime.date(2024, 2, 1),
                consignee='ООО Груз', operation_address='г. Москва',
                equipment='Основная', client_id=client_pk,
                service_company_id=service_pk,
            )

        self.machine_own = make_machine(
            'ТО-100', self.client_user.pk, self.service.pk)
        self.machine_other = make_machine(
            'ТО-200', self.manager.pk, self.manager.pk)

        self.record_own = Maintenance.objects.create(
            machine=self.machine_own, maintenance_type=self.refs['mto'],
            maintenance_date=datetime.date(2024, 3, 1), operating_hours=100,
            order_number='ЗН-100', order_date=datetime.date(2024, 2, 25),
            service_organization=self.service, service_company=self.service,
        )
        self.record_other = Maintenance.objects.create(
            machine=self.machine_other, maintenance_type=self.refs['mto'],
            maintenance_date=datetime.date(2024, 4, 1), operating_hours=200,
            order_number='ЗН-200', order_date=datetime.date(2024, 3, 25),
            service_organization=self.manager, service_company=self.manager,
        )
        self.claim_done = Claim.objects.create(
            machine=self.machine_own,
            failure_date=datetime.date(2024, 5, 1), operating_hours=300,
            failure_node=self.refs['node'], failure_description='Поломка',
            recovery_method=self.refs['method'], used_spare_parts='Прокладка',
            recovery_date=datetime.date(2024, 5, 6),
            service_company=self.service,
        )
        self.claim_open = Claim.objects.create(
            machine=self.machine_own,
            failure_date=datetime.date(2024, 6, 1), operating_hours=350,
            failure_node=self.refs['node'], failure_description='Не завершён',
            recovery_method=self.refs['method'], used_spare_parts='',
            recovery_date=None,
            service_company=self.service,
        )
        self.claim_other = Claim.objects.create(
            machine=self.machine_other,
            failure_date=datetime.date(2024, 7, 1), operating_hours=400,
            failure_node=self.refs['node'], failure_description='Чужая поломка',
            recovery_method=self.refs['method'], used_spare_parts='',
            recovery_date=datetime.date(2024, 7, 3),
            service_company=self.manager,
        )

    def test_downtime_days(self):
        """Расчёт времени простоя: завершённый и незавершённый ремонт."""
        from django.utils import timezone
        self.assertEqual(self.claim_done.downtime_days, 5)
        # Незавершённый ремонт: число дней с даты отказа до сегодня.
        expected_open = (timezone.localdate() - datetime.date(2024, 6, 1)).days
        self.assertEqual(self.claim_open.downtime_days, expected_open)
        self.assertGreater(self.claim_open.downtime_days, 0)

    def test_guest_redirects(self):
        """Гость не имеет доступа к разделам ТО и рекламаций."""
        self.assertEqual(self.client.get('/maintenance/').status_code, 302)
        self.assertEqual(self.client.get('/claims/').status_code, 302)

    def test_client_access(self):
        """Клиент: видит только свои записи, не может редактировать/удалять."""
        self.client.login(username='t_client', password='x')
        # Список ТО
        content = self.client.get('/maintenance/').content.decode('utf-8')
        self.assertIn('ЗН-100', content)
        self.assertNotIn('ЗН-200', content)
        # Страница своей записи ТО
        self.assertEqual(
            self.client.get(f'/maintenance/{self.record_own.pk}/').status_code, 200)
        # Чужая запись ТО — редирект
        self.assertEqual(
            self.client.get(f'/maintenance/{self.record_other.pk}/').status_code, 302)
        # Список рекламаций
        content = self.client.get('/claims/').content.decode('utf-8')
        self.assertIn('Поломка', content)
        self.assertNotIn('Чужая поломка', content)
        self.assertIn('Не завершён', content)
        # Страница своей рекламации
        self.assertEqual(
            self.client.get(f'/claims/{self.claim_done.pk}/').status_code, 200)
        # Чужая рекламация — редирект
        self.assertEqual(
            self.client.get(f'/claims/{self.claim_other.pk}/').status_code, 302)
        # Редактирование и удаление запрещены
        self.assertEqual(
            self.client.get(f'/maintenance/{self.record_own.pk}/edit/').status_code, 403)
        self.assertEqual(
            self.client.get(f'/claims/{self.claim_done.pk}/edit/').status_code, 403)
        self.assertEqual(
            self.client.post(f'/maintenance/{self.record_own.pk}/delete/').status_code, 403)
        self.assertEqual(
            self.client.post(f'/claims/{self.claim_done.pk}/delete/').status_code, 403)
        # Добавление ТО разрешено, рекламации — нет
        self.assertEqual(self.client.get('/maintenance/create/').status_code, 200)
        self.assertEqual(self.client.get('/claims/create/').status_code, 403)

    def test_service_add_claim_no_recovery_date(self):
        """Сервисная организация: добавление рекламации без даты восстановления."""
        from django.utils import timezone
        self.client.login(username='t_service', password='x')
        failure_date = datetime.date(2024, 8, 1)
        response = self.client.post('/claims/create/', {
            'machine': self.machine_own.pk,
            'failure_date': failure_date.isoformat(),
            'operating_hours': 450,
            'failure_node': self.refs['node'].pk,
            'failure_description': 'Новая поломка',
            'recovery_method': self.refs['method'].pk,
            'used_spare_parts': 'Фильтр',
        })
        self.assertEqual(response.status_code, 302)
        claim = Claim.objects.get(failure_description='Новая поломка')
        self.assertIsNone(claim.recovery_date)
        # Незавершённый ремонт: downtime_days — число дней до сегодня, не None.
        expected = (timezone.localdate() - failure_date).days
        self.assertEqual(claim.downtime_days, expected)
        self.assertGreaterEqual(claim.downtime_days, 0)

    def test_service_cannot_edit_or_delete(self):
        """Сервисная организация: не может редактировать и удалять записи."""
        self.client.login(username='t_service', password='x')
        self.assertEqual(
            self.client.get(f'/claims/{self.claim_done.pk}/edit/').status_code, 403)
        self.assertEqual(
            self.client.post(f'/claims/{self.claim_done.pk}/delete/').status_code, 403)

    def test_manager_update_claim_machine_refreshes_service_company(self):
        """Менеджер меняет машину у рекламации — service_company обновляется из новой машины."""
        self.client.login(username='t_manager', password='x')
        # claim_done привязана к machine_own, сервисная компания — self.service.
        self.assertEqual(self.claim_done.service_company, self.service)
        # Меняем машину на machine_other (service_company == self.manager).
        response = self.client.post(
            f'/claims/{self.claim_done.pk}/edit/', {
                'machine': self.machine_other.pk,
                'failure_date': '2024-05-01',
                'operating_hours': 300,
                'failure_node': self.refs['node'].pk,
                'failure_description': 'Поломка',
                'recovery_method': self.refs['method'].pk,
                'used_spare_parts': 'Прокладка',
                'recovery_date': '2024-05-06',
            })
        self.assertEqual(response.status_code, 302)
        self.claim_done.refresh_from_db()
        # Сервисная компания должна совпадать с machine_other.service_company.
        self.assertEqual(
            self.claim_done.service_company,
            self.machine_other.service_company,
        )
        # И это уже не self.service.
        self.assertNotEqual(self.claim_done.service_company, self.service)

    def test_manager_crud(self):
        """Менеджер: полный CRUD для записей ТО и рекламаций."""
        self.client.login(username='t_manager', password='x')
        # Видит все ТО
        content = self.client.get('/maintenance/').content.decode('utf-8')
        self.assertIn('ЗН-100', content)
        self.assertIn('ЗН-200', content)
        # Редактирование ТО
        response = self.client.post(
            f'/maintenance/{self.record_other.pk}/edit/', {
                'machine': self.machine_other.pk,
                'maintenance_type': self.refs['mto'].pk,
                'maintenance_date': '2024-04-10',
                'operating_hours': 220,
                'order_number': 'ЗН-200-ИЗМ',
                'order_date': '2024-04-05',
            })
        self.assertEqual(response.status_code, 302)
        self.record_other.refresh_from_db()
        self.assertEqual(self.record_other.order_number, 'ЗН-200-ИЗМ')
        # Редактирование рекламации — изменение даты восстановления
        response = self.client.post(
            f'/claims/{self.claim_done.pk}/edit/', {
                'machine': self.machine_own.pk,
                'failure_date': '2024-05-01',
                'operating_hours': 300,
                'failure_node': self.refs['node'].pk,
                'failure_description': 'Поломка',
                'recovery_method': self.refs['method'].pk,
                'used_spare_parts': 'Прокладка',
                'recovery_date': '2024-05-08',
            })
        self.assertEqual(response.status_code, 302)
        self.claim_done.refresh_from_db()
        self.assertEqual(self.claim_done.downtime_days, 7)
        # Завершение незакрытого ремонта
        response = self.client.post(
            f'/claims/{self.claim_open.pk}/edit/', {
                'machine': self.machine_own.pk,
                'failure_date': '2024-06-01',
                'operating_hours': 350,
                'failure_node': self.refs['node'].pk,
                'failure_description': 'Не завершён',
                'recovery_method': self.refs['method'].pk,
                'used_spare_parts': '',
                'recovery_date': '2024-06-10',
            })
        self.assertEqual(response.status_code, 302)
        self.claim_open.refresh_from_db()
        self.assertEqual(self.claim_open.downtime_days, 9)
        # Удаление записей
        self.assertEqual(
            self.client.post(
                f'/maintenance/{self.record_other.pk}/delete/').status_code, 302)
        self.assertFalse(
            Maintenance.objects.filter(pk=self.record_other.pk).exists())
        self.assertEqual(
            self.client.post(
                f'/claims/{self.claim_other.pk}/delete/').status_code, 302)
        self.assertFalse(
            Claim.objects.filter(pk=self.claim_other.pk).exists())
        # GET-удаление не выполняет удаление
        self.assertEqual(
            self.client.get(
                f'/claims/{self.claim_done.pk}/delete/').status_code, 302)
        self.assertTrue(
            Claim.objects.filter(pk=self.claim_done.pk).exists())
