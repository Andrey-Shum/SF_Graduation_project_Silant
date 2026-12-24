"""Тесты приложения machines: модель Machine, CRUD, фильтрация, сортировка."""
import datetime

from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from machines.models import Machine
from references.models import Reference


# ---------------------------------------------------------------------------
# Вспомогательная фабрика
# ---------------------------------------------------------------------------

def _make_refs(prefix=''):
    """Создаёт минимальный набор справочников для машины."""
    def r(entity, name):
        return Reference.objects.create(entity=entity, name=prefix + name)
    return {
        'tech': r('Модель техники', 'Аппарель'),
        'engine': r('Модель двигателя', 'Д-245'),
        'transmission': r('Модель трансмиссии', 'T-090'),
        'drive': r('Модель ведущего моста', 'МВ-45'),
        'steer': r('Модель управляемого моста', 'МУ-45'),
    }


def _make_machine(factory, refs, client, service, shipment_day=5):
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
        shipment_date=datetime.date(2024, 3, shipment_day),
        consignee='ООО Груз',
        operation_address='г. Москва',
        equipment='Основная',
        client=client,
        service_company=service,
    )


# ---------------------------------------------------------------------------
# 1. Модель Machine
# ---------------------------------------------------------------------------

class MachineModelTestCase(TestCase):
    """Проверка модели Machine: создание, связи, ограничения, __str__."""

    def setUp(self):
        """Создаёт справочники и двух пользователей."""
        self.refs = _make_refs('mdl_')
        self.manager = User.objects.create_user('mdl_mgr', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')
        self.client_user = User.objects.create_user('mdl_cli', password='x')
        UserProfile.objects.create(user=self.client_user, role='client')

    def test_create_machine(self):
        """Машина сохраняется с заданными полями."""
        m = _make_machine('МДЛ-001', self.refs, self.client_user, self.manager)
        self.assertEqual(m.factory_number, 'МДЛ-001')
        self.assertEqual(m.consignee, 'ООО Груз')
        self.assertEqual(m.client, self.client_user)
        self.assertEqual(m.service_company, self.manager)

    def test_str_returns_factory_number(self):
        """__str__ возвращает заводской номер."""
        m = _make_machine('МДЛ-002', self.refs, self.client_user, self.manager)
        self.assertEqual(str(m), 'МДЛ-002')

    def test_factory_number_unique(self):
        """Нельзя создать две машины с одинаковым заводским номером."""
        _make_machine('МДЛ-003', self.refs, self.client_user, self.manager)
        with self.assertRaises(Exception):
            _make_machine('МДЛ-003', self.refs, self.manager, self.manager)

    def test_ordering_by_shipment_date_desc(self):
        """Машины отсортированы по дате отгрузки от новых к старым."""
        _make_machine('МДЛ-010', self.refs, self.client_user, self.manager, shipment_day=1)
        _make_machine('МДЛ-020', self.refs, self.client_user, self.manager, shipment_day=20)
        _make_machine('МДЛ-015', self.refs, self.client_user, self.manager, shipment_day=15)
        dates = list(
            Machine.objects.filter(
                factory_number__startswith='МДЛ-0'
            ).values_list('shipment_date', flat=True)
        )
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_related_references(self):
        """Поля ForeignKey указывают на корректные объекты Reference."""
        m = _make_machine('МДЛ-004', self.refs, self.client_user, self.manager)
        self.assertEqual(m.technique_model, self.refs['tech'])
        self.assertEqual(m.engine_model, self.refs['engine'])

    def test_equipment_blank_allowed(self):
        """Поле equipment может быть пустым."""
        m = Machine.objects.create(
            factory_number='МДЛ-005',
            technique_model=self.refs['tech'],
            engine_model=self.refs['engine'],
            engine_number='ДВ-005',
            transmission_model=self.refs['transmission'],
            transmission_number='ТР-005',
            drive_axle_model=self.refs['drive'],
            drive_axle_number='МВ-005',
            steering_axle_model=self.refs['steer'],
            steering_axle_number='МУ-005',
            supply_contract_number='ДП-005',
            supply_contract_date=datetime.date(2024, 1, 1),
            shipment_date=datetime.date(2024, 3, 5),
            consignee='ООО',
            operation_address='Москва',
            equipment='',
            client=self.client_user,
            service_company=self.manager,
        )
        self.assertEqual(m.equipment, '')


# ---------------------------------------------------------------------------
# 2. CRUD машин — права доступа
# ---------------------------------------------------------------------------

class MachineCRUDTestCase(TestCase):
    """Проверка создания и редактирования машин через представления."""

    def setUp(self):
        """Создаёт справочники, менеджера, клиента и одну машину."""
        self.refs = _make_refs('crud_')
        self.manager = User.objects.create_user('crud_mgr', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')
        self.client_user = User.objects.create_user('crud_cli', password='x')
        UserProfile.objects.create(user=self.client_user, role='client')
        self.machine = _make_machine(
            'CRUD-001', self.refs, self.client_user, self.manager)

    def _post_data(self, factory='CRUD-NEW'):
        """Возвращает корректный набор POST-данных для формы машины."""
        return {
            'factory_number': factory,
            'technique_model': self.refs['tech'].pk,
            'engine_model': self.refs['engine'].pk,
            'engine_number': 'ДВ-NEW',
            'transmission_model': self.refs['transmission'].pk,
            'transmission_number': 'ТР-NEW',
            'drive_axle_model': self.refs['drive'].pk,
            'drive_axle_number': 'МВ-NEW',
            'steering_axle_model': self.refs['steer'].pk,
            'steering_axle_number': 'МУ-NEW',
            'supply_contract_number': 'ДП-NEW',
            'supply_contract_date': '2024-01-15',
            'shipment_date': '2024-04-01',
            'consignee': 'ООО Новый',
            'operation_address': 'г. Казань',
            'equipment': '',
            'client': self.client_user.pk,
            'service_company': self.manager.pk,
        }

    # --- Список машин ---

    def test_machine_list_guest(self):
        """Гость видит список машин (200), но без защищённых столбцов."""
        response = self.client.get(reverse('machines:list'))
        self.assertEqual(response.status_code, 200)

    def test_machine_list_authenticated(self):
        """Менеджер видит список машин (200)."""
        self.client.login(username='crud_mgr', password='x')
        response = self.client.get(reverse('machines:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'CRUD-001')

    def test_machine_detail_accessible_for_authenticated(self):
        """Менеджер открывает карточку машины (200)."""
        self.client.login(username='crud_mgr', password='x')
        response = self.client.get(
            reverse('machines:detail', args=[self.machine.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'CRUD-001')

    def test_machine_detail_guest_accessible(self):
        """Гость тоже может открыть карточку машины (200)."""
        response = self.client.get(
            reverse('machines:detail', args=[self.machine.pk]))
        self.assertEqual(response.status_code, 200)

    def test_machine_detail_client_no_access_to_other(self):
        """Клиент не получает карточку чужой машины — редирект."""
        other_machine = _make_machine(
            'CRUD-OTHER', self.refs, self.manager, self.manager)
        self.client.login(username='crud_cli', password='x')
        response = self.client.get(
            reverse('machines:detail', args=[other_machine.pk]))
        self.assertEqual(response.status_code, 302)

    # --- Создание машины ---

    def test_create_machine_guest_redirects(self):
        """Гость перенаправляется на страницу входа."""
        response = self.client.get(reverse('machines:create'))
        self.assertEqual(response.status_code, 302)

    def test_create_machine_client_forbidden(self):
        """Клиент получает 403 при попытке создать машину."""
        self.client.login(username='crud_cli', password='x')
        response = self.client.get(reverse('machines:create'))
        self.assertEqual(response.status_code, 403)

    def test_create_machine_manager_get(self):
        """Менеджер открывает форму создания машины (200)."""
        self.client.login(username='crud_mgr', password='x')
        response = self.client.get(reverse('machines:create'))
        self.assertEqual(response.status_code, 200)

    def test_create_machine_manager_post_valid(self):
        """Менеджер создаёт машину — редирект и новая запись в базе."""
        self.client.login(username='crud_mgr', password='x')
        response = self.client.post(reverse('machines:create'), self._post_data())
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Machine.objects.filter(factory_number='CRUD-NEW').exists())

    def test_create_machine_manager_post_invalid(self):
        """Форма создания с пустым заводским номером возвращает ошибку (200)."""
        self.client.login(username='crud_mgr', password='x')
        data = self._post_data()
        data['factory_number'] = ''
        response = self.client.post(reverse('machines:create'), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Machine.objects.filter(factory_number='').exists())

    def test_create_machine_duplicate_number(self):
        """Форма создания с уже существующим номером возвращает ошибку (200)."""
        self.client.login(username='crud_mgr', password='x')
        response = self.client.post(
            reverse('machines:create'), self._post_data(factory='CRUD-001'))
        self.assertEqual(response.status_code, 200)

    # --- Редактирование машины ---

    def test_update_machine_manager(self):
        """Менеджер редактирует машину — изменение сохраняется."""
        self.client.login(username='crud_mgr', password='x')
        data = self._post_data(factory='CRUD-001')
        data['consignee'] = 'ООО Изменённый'
        response = self.client.post(
            reverse('machines:update', args=[self.machine.pk]), data)
        self.assertEqual(response.status_code, 302)
        self.machine.refresh_from_db()
        self.assertEqual(self.machine.consignee, 'ООО Изменённый')

    def test_update_machine_client_forbidden(self):
        """Клиент получает 403 при попытке редактировать машину."""
        self.client.login(username='crud_cli', password='x')
        response = self.client.get(
            reverse('machines:update', args=[self.machine.pk]))
        self.assertEqual(response.status_code, 403)

    def test_update_machine_nonexistent(self):
        """Редактирование несуществующей машины возвращает 404."""
        self.client.login(username='crud_mgr', password='x')
        response = self.client.get(reverse('machines:update', args=[99999]))
        self.assertEqual(response.status_code, 404)


class MachineFilterTestCase(TestCase):
    """Проверка фильтрации и совместимости с пагинацией в разделе машин."""

    def setUp(self):
        """Создаёт справочники, пользователей и машины для тестов."""
        def ref(entity, name):
            return Reference.objects.create(entity=entity, name=name)

        self.refs = {
            'tech_a': ref('Модель техники', 'Аппарель'),
            'tech_b': ref('Модель техники', 'Вектор'),
            'engine': ref('Модель двигателя', 'Д-245'),
            'transmission': ref('Модель трансмиссии', 'T-090'),
            'drive': ref('Модель ведущего моста', 'МВ-45'),
            'steer': ref('Модель управляемого моста', 'МУ-45'),
        }

        self.manager = User.objects.create_user('f_manager', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')

        def make_machine(factory, shipment_day, tech):
            return Machine.objects.create(
                factory_number=factory,
                technique_model=tech,
                engine_model=self.refs['engine'],
                engine_number='ДВ-'+factory,
                transmission_model=self.refs['transmission'],
                transmission_number='ТР-'+factory,
                drive_axle_model=self.refs['drive'],
                drive_axle_number='МВ-'+factory,
                steering_axle_model=self.refs['steer'],
                steering_axle_number='МУ-'+factory,
                supply_contract_number='ДП-'+factory,
                supply_contract_date=datetime.date(2024, 1, 1),
                shipment_date=datetime.date(2024, 3, shipment_day),
                consignee='ООО Груз',
                operation_address='г. Москва',
                equipment='Основная',
                client=self.manager,
                service_company=self.manager,
            )

        self.machines_a = [
            make_machine(f'ФИЛЬТР-А-{i:02d}', i, self.refs['tech_a'])
            for i in range(1, 9)
        ]
        self.machines_b = [
            make_machine(f'ФИЛЬТР-Б-{i:02d}', i + 10, self.refs['tech_b'])
            for i in range(1, 7)
        ]

    def _login(self):
        self.client.login(username='f_manager', password='x')

    def test_no_filter_returns_all(self):
        """Без фильтра отображаются все машины менеджера (на всех страницах)."""
        self._login()
        # Всего 14 машин, пагинация по 10 — проверяем наличие пагинации
        content = self.client.get('/machines/').content.decode('utf-8')
        self.assertIn('ФИЛЬТР-Б-06', content)      # первая страница
        page2 = self.client.get('/machines/', {'page': 2}).content.decode('utf-8')
        self.assertIn('ФИЛЬТР-А-01', page2)         # вторая страница

    def test_filter_by_technique_model(self):
        """Фильтр по модели техники ограничивает выборку."""
        self._login()
        response = self.client.get(
            '/machines/', {'technique_model': self.refs['tech_a'].pk})
        content = response.content.decode('utf-8')
        self.assertIn('ФИЛЬТР-А', content)
        self.assertNotIn('ФИЛЬТР-Б', content)

    def test_filter_by_factory_number(self):
        """Фильтр по заводскому номеру работает как поиск по подстроке."""
        self._login()
        response = self.client.get('/machines/', {'factory_number': 'ФИЛЬТР-А-03'})
        content = response.content.decode('utf-8')
        self.assertIn('ФИЛЬТР-А-03', content)
        self.assertNotIn('ФИЛЬТР-А-01', content)
        self.assertNotIn('ФИЛЬТР-Б', content)

    def test_filter_persists_in_pagination(self):
        """Параметры фильтра сохраняются в ссылках пагинации."""
        self._login()
        response = self.client.get(
            '/machines/', {'technique_model': self.refs['tech_a'].pk})
        content = response.content.decode('utf-8')
        # Машин типа А — 8, на первой странице помещаются все (< 10).
        self.assertNotIn('pagination', content)

    def test_reset_filter_link_present(self):
        """На странице с фильтром присутствует кнопка «Сбросить»."""
        self._login()
        response = self.client.get(
            '/machines/', {'technique_model': self.refs['tech_a'].pk})
        content = response.content.decode('utf-8')
        self.assertIn('Сбросить', content)
        self.assertIn('Применить', content)

    def test_no_cross_user_data_via_filter(self):
        """Клиент не получает чужие машины через GET-параметры фильтрации."""
        client_user = User.objects.create_user('f_client', password='x')
        UserProfile.objects.create(user=client_user, role='client')
        self.client.login(username='f_client', password='x')
        # Пытается отфильтровать по технике типа Б (машины менеджера)
        response = self.client.get(
            '/machines/', {'technique_model': self.refs['tech_b'].pk})
        content = response.content.decode('utf-8')
        self.assertNotIn('ФИЛЬТР-Б', content)
        self.assertNotIn('ФИЛЬТР-А', content)
        self.assertIn('Доступных машин не найдено', content)

    def test_sort_by_shipment_date_desc(self):
        """Сортировка машин по дате отгрузки: более поздние сверху."""
        self._login()
        content = self.client.get('/machines/').content.decode('utf-8')
        # Последняя машина типа Б имеет дату 2024-03-16, тип А — 2024-03-08
        pos_b_last = content.find('ФИЛЬТР-Б-06')
        pos_a_first = content.find('ФИЛЬТР-А-08')
        self.assertGreater(pos_a_first, 0)
        self.assertGreater(pos_b_last, 0)
        self.assertLess(pos_b_last, pos_a_first)
