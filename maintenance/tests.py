import datetime

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import UserProfile
from machines.models import Machine
from maintenance.models import Maintenance
from references.models import Reference


class MaintenanceFilterTestCase(TestCase):
    """Проверка фильтрации в разделе технического обслуживания."""

    def setUp(self):
        """Создаёт справочники, пользователей и записи ТО для тестов."""
        def ref(entity, name):
            return Reference.objects.create(entity=entity, name=name)

        self.refs = {
            'tech': ref('Модель техники', 'Аппарель'),
            'engine': ref('Модель двигателя', 'Д-245'),
            'transmission': ref('Модель трансмиссии', 'T-090'),
            'drive': ref('Модель ведущего моста', 'МВ-45'),
            'steer': ref('Модель управляемого моста', 'МУ-45'),
            'mto_a': ref('Вид ТО', 'ТО-1'),
            'mto_b': ref('Вид ТО', 'ТО-2'),
        }

        self.manager = User.objects.create_user('mf_manager', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')
        self.svc1 = User.objects.create_user('mf_svc1', password='x')
        UserProfile.objects.create(user=self.svc1, role='service')
        self.svc2 = User.objects.create_user('mf_svc2', password='x')
        UserProfile.objects.create(user=self.svc2, role='service')

        def make_machine(factory, service):
            r = self.refs
            return Machine.objects.create(
                factory_number=factory, technique_model=r['tech'],
                engine_model=r['engine'], engine_number='Д'+factory,
                transmission_model=r['transmission'], transmission_number='Т'+factory,
                drive_axle_model=r['drive'], drive_axle_number='В'+factory,
                steering_axle_model=r['steer'], steering_axle_number='У'+factory,
                supply_contract_number='С'+factory,
                supply_contract_date=datetime.date(2024, 1, 1),
                shipment_date=datetime.date(2024, 2, 1),
                consignee='ООО', operation_address='Москва', equipment='',
                client=self.manager, service_company=service,
            )

        self.m1 = make_machine('MF-1', self.svc1)
        self.m2 = make_machine('MF-2', self.svc2)

        self.r1 = Maintenance.objects.create(
            machine=self.m1, maintenance_type=self.refs['mto_a'],
            maintenance_date=datetime.date(2024, 3, 1), operating_hours=100,
            order_number='ЗН-А-1', order_date=datetime.date(2024, 2, 25),
            service_organization=self.svc1, service_company=self.svc1,
        )
        self.r2 = Maintenance.objects.create(
            machine=self.m2, maintenance_type=self.refs['mto_b'],
            maintenance_date=datetime.date(2024, 4, 1), operating_hours=200,
            order_number='ЗН-Б-2', order_date=datetime.date(2024, 3, 25),
            service_organization=self.svc2, service_company=self.svc2,
        )

    def test_filter_by_maintenance_type(self):
        """Фильтр по виду ТО ограничивает список."""
        self.client.login(username='mf_manager', password='x')
        response = self.client.get(
            '/maintenance/', {'maintenance_type': self.refs['mto_a'].pk})
        content = response.content.decode('utf-8')
        self.assertIn('ЗН-А-1', content)
        self.assertNotIn('ЗН-Б-2', content)

    def test_filter_by_service_company(self):
        """Фильтр по сервисной компании ограничивает список."""
        self.client.login(username='mf_manager', password='x')
        response = self.client.get(
            '/maintenance/',
            {'machine__service_company': self.svc2.pk})
        content = response.content.decode('utf-8')
        self.assertIn('ЗН-Б-2', content)
        self.assertNotIn('ЗН-А-1', content)

    def test_filter_does_not_expose_other_user_records(self):
        """Сервисная организация 1 не видит записи ТО организации 2."""
        self.client.login(username='mf_svc1', password='x')
        response = self.client.get(
            '/maintenance/',
            {'machine__service_company': self.svc2.pk})
        content = response.content.decode('utf-8')
        self.assertNotIn('ЗН-Б-2', content)
        self.assertNotIn('MF-2', content)
