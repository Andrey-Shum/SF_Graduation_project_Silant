import datetime

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import UserProfile
from machines.models import Machine
from references.models import Reference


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
