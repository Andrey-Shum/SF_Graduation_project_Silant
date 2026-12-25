"""Тесты приложения maintenance: модель, создание и фильтрация."""

import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from machines.models import Machine
from maintenance.models import Maintenance
from references.models import Reference


def _make_refs(prefix=''):
    """Создаёт минимальный набор справочников."""

    def r(entity, name):
        return Reference.objects.create(
            entity=entity,
            name=prefix + name,
        )

    return {
        'tech': r('Модель техники', 'Аппарель'),
        'engine': r('Модель двигателя', 'Д-245'),
        'transmission': r('Модель трансмиссии', 'T-090'),
        'drive': r('Модель ведущего моста', 'МВ-45'),
        'steer': r('Модель управляемого моста', 'МУ-45'),
        'mto_a': r('Вид ТО', 'ТО-1'),
        'mto_b': r('Вид ТО', 'ТО-2'),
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


class MaintenanceModelTestCase(TestCase):
    """Проверка модели Maintenance."""

    def setUp(self):
        self.refs = _make_refs('mm_')

        self.manager = User.objects.create_user(
            'mm_mgr',
            password='x',
        )
        UserProfile.objects.create(
            user=self.manager,
            role='manager',
        )

        self.service = User.objects.create_user(
            'mm_svc',
            password='x',
        )
        UserProfile.objects.create(
            user=self.service,
            role='service',
        )

        self.machine = _make_machine(
            'MM-001',
            self.refs,
            self.manager,
            self.service,
        )

    def test_create_maintenance(self):
        """Запись ТО сохраняется с корректными полями."""

        record = Maintenance.objects.create(
            machine=self.machine,
            maintenance_type=self.refs['mto_a'],
            maintenance_date=datetime.date(2024, 4, 1),
            operating_hours=250,
            order_number='ЗН-ММ-001',
            order_date=datetime.date(2024, 3, 25),
            service_organization=self.service,
            service_company=self.service,
        )

        self.assertEqual(record.machine, self.machine)
        self.assertEqual(record.operating_hours, 250)
        self.assertEqual(record.order_number, 'ЗН-ММ-001')

    def test_str_representation(self):
        """Строковое представление содержит ТО и заводской номер."""

        record = Maintenance.objects.create(
            machine=self.machine,
            maintenance_type=self.refs['mto_a'],
            maintenance_date=datetime.date(2024, 5, 10),
            operating_hours=300,
            order_number='ЗН-ММ-002',
            order_date=datetime.date(2024, 5, 5),
            service_organization=self.service,
            service_company=self.service,
        )

        self.assertIn('ТО', str(record))
        self.assertIn('MM-001', str(record))

    def test_cascade_delete_with_machine(self):
        """Удаление машины удаляет связанные записи ТО."""

        Maintenance.objects.create(
            machine=self.machine,
            maintenance_type=self.refs['mto_a'],
            maintenance_date=datetime.date(2024, 5, 10),
            operating_hours=300,
            order_number='ЗН-ММ-003',
            order_date=datetime.date(2024, 5, 5),
            service_organization=self.service,
            service_company=self.service,
        )

        machine_pk = self.machine.pk
        self.machine.delete()

        self.assertFalse(
            Maintenance.objects.filter(
                machine_id=machine_pk
            ).exists()
        )

    def test_ordering_by_date_desc(self):
        """Записи ТО сортируются по дате от новых к старым."""

        for day in [5, 15, 25]:
            Maintenance.objects.create(
                machine=self.machine,
                maintenance_type=self.refs['mto_a'],
                maintenance_date=datetime.date(2024, 6, day),
                operating_hours=100 + day,
                order_number=f'ЗН-{day}',
                order_date=datetime.date(2024, 6, 1),
                service_organization=self.service,
                service_company=self.service,
            )

        dates = list(
            Maintenance.objects.filter(
                machine=self.machine
            ).values_list('maintenance_date', flat=True)
        )

        self.assertEqual(
            dates,
            sorted(dates, reverse=True),
        )


class MaintenanceCreateTestCase(TestCase):
    """Проверка добавления ТО и разграничения доступа."""

    def setUp(self):
        self.refs = _make_refs('mc_')

        self.manager = User.objects.create_user(
            'mc_mgr',
            password='x',
        )
        UserProfile.objects.create(
            user=self.manager,
            role='manager',
        )

        self.service = User.objects.create_user(
            'mc_svc',
            password='x',
        )
        UserProfile.objects.create(
            user=self.service,
            role='service',
        )

        self.client_user = User.objects.create_user(
            'mc_cli',
            password='x',
        )
        UserProfile.objects.create(
            user=self.client_user,
            role='client',
        )

        self.machine = _make_machine(
            'MC-001',
            self.refs,
            self.client_user,
            self.service,
        )

    def _post_data(self):
        """Корректные данные формы добавления ТО."""

        return {
            'machine': self.machine.pk,
            'maintenance_type': self.refs['mto_a'].pk,
            'maintenance_date': '2024-07-01',
            'operating_hours': 400,
            'order_number': 'ЗН-МС-001',
            'order_date': '2024-06-25',
        }

    def test_guest_redirects(self):
        """Гость не может добавить запись ТО."""

        response = self.client.post(
            reverse('maintenance:create'),
            self._post_data(),
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Maintenance.objects.filter(
                order_number='ЗН-МС-001'
            ).exists()
        )

    def test_client_can_create(self):
        """Клиент может добавить ТО для своей машины."""

        self.client.login(
            username='mc_cli',
            password='x',
        )

        response = self.client.post(
            reverse('maintenance:create'),
            self._post_data(),
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Maintenance.objects.filter(
                order_number='ЗН-МС-001'
            ).exists()
        )

    def test_service_auto_assigns_service_company(self):
        """Сервисная компания автоматически берётся из машины."""

        self.client.login(
            username='mc_svc',
            password='x',
        )

        self.client.post(
            reverse('maintenance:create'),
            self._post_data(),
        )

        record = Maintenance.objects.get(
            order_number='ЗН-МС-001'
        )

        self.assertEqual(
            record.service_company,
            self.service,
        )

    def test_client_record_uses_machine_service_company(self):
        """Если клиент не выбрал организацию, берётся компания машины."""

        self.client.login(
            username='mc_cli',
            password='x',
        )

        self.client.post(
            reverse('maintenance:create'),
            self._post_data(),
        )

        record = Maintenance.objects.get(
            order_number='ЗН-МС-001'
        )

        self.assertEqual(
            record.service_organization,
            self.service,
        )

    def test_invalid_form_returns_200(self):
        """Пустой номер заказ-наряда вызывает ошибку формы."""

        self.client.login(
            username='mc_cli',
            password='x',
        )

        data = self._post_data()
        data['order_number'] = ''

        response = self.client.post(
            reverse('maintenance:create'),
            data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Maintenance.objects.filter(
                order_number=''
            ).exists()
        )

    def test_client_cannot_add_to_other_machine(self):
        """Клиент не может добавить ТО для чужой машины."""

        other_machine = _make_machine(
            'MC-OTHER',
            self.refs,
            self.manager,
            self.service,
        )

        self.client.login(
            username='mc_cli',
            password='x',
        )

        data = self._post_data()
        data['machine'] = other_machine.pk

        response = self.client.post(
            reverse('maintenance:create'),
            data,
        )

        self.assertIn(
            response.status_code,
            [200, 403],
        )


class MaintenanceFilterTestCase(TestCase):
    """Проверка фильтрации записей ТО."""

    def setUp(self):
        def ref(entity, name):
            return Reference.objects.create(
                entity=entity,
                name=name,
            )

        self.refs = {
            'tech': ref('Модель техники', 'Аппарель'),
            'engine': ref('Модель двигателя', 'Д-245'),
            'transmission': ref('Модель трансмиссии', 'T-090'),
            'drive': ref('Модель ведущего моста', 'МВ-45'),
            'steer': ref('Модель управляемого моста', 'МУ-45'),
            'mto_a': ref('Вид ТО', 'ТО-1'),
            'mto_b': ref('Вид ТО', 'ТО-2'),
        }

        self.manager = User.objects.create_user(
            'mf_manager',
            password='x',
        )
        UserProfile.objects.create(
            user=self.manager,
            role='manager',
        )

        self.svc1 = User.objects.create_user(
            'mf_svc1',
            password='x',
        )
        UserProfile.objects.create(
            user=self.svc1,
            role='service',
        )

        self.svc2 = User.objects.create_user(
            'mf_svc2',
            password='x',
        )
        UserProfile.objects.create(
            user=self.svc2,
            role='service',
        )

        def make_machine(factory, service):
            r = self.refs

            return Machine.objects.create(
                factory_number=factory,
                technique_model=r['tech'],
                engine_model=r['engine'],
                engine_number='Д' + factory,
                transmission_model=r['transmission'],
                transmission_number='Т' + factory,
                drive_axle_model=r['drive'],
                drive_axle_number='В' + factory,
                steering_axle_model=r['steer'],
                steering_axle_number='У' + factory,
                supply_contract_number='С' + factory,
                supply_contract_date=datetime.date(2024, 1, 1),
                shipment_date=datetime.date(2024, 2, 1),
                consignee='ООО',
                operation_address='Москва',
                equipment='',
                client=self.manager,
                service_company=service,
            )

        self.m1 = make_machine('MF-1', self.svc1)
        self.m2 = make_machine('MF-2', self.svc2)

        self.r1 = Maintenance.objects.create(
            machine=self.m1,
            maintenance_type=self.refs['mto_a'],
            maintenance_date=datetime.date(2024, 3, 1),
            operating_hours=100,
            order_number='ЗН-А-1',
            order_date=datetime.date(2024, 2, 25),
            service_organization=self.svc1,
            service_company=self.svc1,
        )

        self.r2 = Maintenance.objects.create(
            machine=self.m2,
            maintenance_type=self.refs['mto_b'],
            maintenance_date=datetime.date(2024, 4, 1),
            operating_hours=200,
            order_number='ЗН-Б-2',
            order_date=datetime.date(2024, 3, 25),
            service_organization=self.svc2,
            service_company=self.svc2,
        )

    def test_filter_by_maintenance_type(self):
        """Фильтр по виду ТО ограничивает список."""

        self.client.login(
            username='mf_manager',
            password='x',
        )

        response = self.client.get(
            '/maintenance/',
            {'maintenance_type': self.refs['mto_a'].pk},
        )

        content = response.content.decode('utf-8')

        self.assertIn('ЗН-А-1', content)
        self.assertNotIn('ЗН-Б-2', content)

    def test_filter_by_service_company(self):
        """Фильтр использует поле service_company самой записи ТО."""

        self.client.login(
            username='mf_manager',
            password='x',
        )

        response = self.client.get(
            '/maintenance/',
            {'service_company': self.svc2.pk},
        )

        content = response.content.decode('utf-8')

        self.assertIn('ЗН-Б-2', content)
        self.assertNotIn('ЗН-А-1', content)

    def test_filter_does_not_expose_other_user_records(self):
        """Сервисная организация не видит чужие записи ТО."""

        self.client.login(
            username='mf_svc1',
            password='x',
        )

        response = self.client.get(
            '/maintenance/',
            {'service_company': self.svc2.pk},
        )

        content = response.content.decode('utf-8')

        self.assertNotIn('ЗН-Б-2', content)
        self.assertNotIn('MF-2', content)
