"""Тесты приложения accounts: авторизация, роли, главная страница, поиск."""
import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from accounts.permissions import (
    can_add_claim,
    can_add_maintenance,
    can_view_records,
    get_user_role,
    is_client,
    is_manager,
    is_service,
    machine_access_allowed,
    user_machines,
)
from machines.models import Machine
from references.models import Reference


# ---------------------------------------------------------------------------
# Вспомогательная фабрика машин
# ---------------------------------------------------------------------------

def _make_refs():
    """Создаёт минимальный набор справочников для машины."""
    def r(entity, name):
        return Reference.objects.create(entity=entity, name=name)
    return {
        'tech': r('Модель техники', 'Аппарель'),
        'engine': r('Модель двигателя', 'Д-245'),
        'transmission': r('Модель трансмиссии', 'T-090'),
        'drive': r('Модель ведущего моста', 'МВ-45'),
        'steer': r('Модель управляемого моста', 'МУ-45'),
    }


def _make_machine(factory, refs, client, service, shipment_day=1):
    """Создаёт тестовую машину с заданными пользователями."""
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
# 1. Модель UserProfile
# ---------------------------------------------------------------------------

class UserProfileModelTestCase(TestCase):
    """Проверка модели UserProfile и её связи с User."""

    def setUp(self):
        """Создаёт трёх пользователей с разными ролями."""
        self.user_manager = User.objects.create_user('acc_mgr', password='x')
        self.user_client = User.objects.create_user('acc_cli', password='x')
        self.user_service = User.objects.create_user('acc_svc', password='x')
        UserProfile.objects.create(user=self.user_manager, role='manager',
                                   company_name='Силант')
        UserProfile.objects.create(user=self.user_client, role='client',
                                   company_name='ООО Покупатель')
        UserProfile.objects.create(user=self.user_service, role='service',
                                   company_name='ООО Сервис')

    def test_str_representation(self):
        """__str__ возвращает имя пользователя и читаемое название роли."""
        p = self.user_manager.profile
        self.assertIn('acc_mgr', str(p))
        self.assertIn('Менеджер', str(p))

    def test_role_choices(self):
        """Поле role принимает все допустимые значения."""
        self.assertEqual(self.user_manager.profile.role, 'manager')
        self.assertEqual(self.user_client.profile.role, 'client')
        self.assertEqual(self.user_service.profile.role, 'service')

    def test_company_name_stored(self):
        """Поле company_name сохраняется и читается корректно."""
        self.assertEqual(self.user_service.profile.company_name, 'ООО Сервис')

    def test_one_to_one_relation(self):
        """Удаление User удаляет связанный профиль (CASCADE)."""
        uid = self.user_client.pk
        self.user_client.delete()
        self.assertFalse(UserProfile.objects.filter(user_id=uid).exists())

    def test_profile_without_company_name(self):
        """Профиль можно создать без названия организации."""
        user = User.objects.create_user('acc_no_company', password='x')
        profile = UserProfile.objects.create(user=user, role='client')
        self.assertEqual(profile.company_name, '')


# ---------------------------------------------------------------------------
# 2. Функции разграничения прав доступа
# ---------------------------------------------------------------------------

class PermissionFunctionsTestCase(TestCase):
    """Проверка вспомогательных функций из accounts.permissions."""

    def setUp(self):
        """Создаёт пользователей всех ролей и анонимного пользователя."""
        self.refs = _make_refs()
        self.manager = User.objects.create_user('pm_manager', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')
        self.client_user = User.objects.create_user('pm_client', password='x')
        UserProfile.objects.create(user=self.client_user, role='client')
        self.service = User.objects.create_user('pm_service', password='x')
        UserProfile.objects.create(user=self.service, role='service')
        self.no_profile = User.objects.create_user('pm_noprofile', password='x')

        self.machine_client = _make_machine(
            'PM-100', self.refs, self.client_user, self.service)
        self.machine_other = _make_machine(
            'PM-200', self.refs, self.manager, self.manager)

    def test_get_user_role_guest(self):
        """Гость (анонимный пользователь) получает роль «guest»."""
        from django.contrib.auth.models import AnonymousUser
        self.assertEqual(get_user_role(AnonymousUser()), 'guest')

    def test_get_user_role_superuser(self):
        """Суперпользователь автоматически получает роль «manager»."""
        su = User.objects.create_superuser('pm_su', password='x')
        self.assertEqual(get_user_role(su), 'manager')

    def test_get_user_role_no_profile(self):
        """Пользователь без профиля получает роль «authorized»."""
        self.assertEqual(get_user_role(self.no_profile), 'authorized')

    def test_is_manager(self):
        """is_manager возвращает True только для роли «manager»."""
        self.assertTrue(is_manager(self.manager))
        self.assertFalse(is_manager(self.client_user))
        self.assertFalse(is_manager(self.service))

    def test_is_client(self):
        """is_client возвращает True только для роли «client»."""
        self.assertTrue(is_client(self.client_user))
        self.assertFalse(is_client(self.manager))
        self.assertFalse(is_client(self.service))

    def test_is_service(self):
        """is_service возвращает True только для роли «service»."""
        self.assertTrue(is_service(self.service))
        self.assertFalse(is_service(self.manager))
        self.assertFalse(is_service(self.client_user))

    def test_user_machines_manager_sees_all(self):
        """Менеджер видит все машины."""
        qs = user_machines(self.manager)
        self.assertEqual(qs.count(), Machine.objects.count())

    def test_user_machines_client_sees_own(self):
        """Клиент видит только свои машины."""
        qs = user_machines(self.client_user)
        pks = list(qs.values_list('pk', flat=True))
        self.assertIn(self.machine_client.pk, pks)
        self.assertNotIn(self.machine_other.pk, pks)

    def test_user_machines_service_sees_own(self):
        """Сервисная организация видит только закреплённые за ней машины."""
        qs = user_machines(self.service)
        pks = list(qs.values_list('pk', flat=True))
        self.assertIn(self.machine_client.pk, pks)
        self.assertNotIn(self.machine_other.pk, pks)

    def test_user_machines_no_profile_empty(self):
        """Пользователь без профиля не видит ни одной машины."""
        qs = user_machines(self.no_profile)
        self.assertEqual(qs.count(), 0)

    def test_machine_access_allowed_client_own(self):
        """Клиент имеет доступ к своей машине."""
        self.assertTrue(
            machine_access_allowed(self.client_user, self.machine_client))

    def test_machine_access_denied_client_other(self):
        """Клиент не имеет доступа к чужой машине."""
        self.assertFalse(
            machine_access_allowed(self.client_user, self.machine_other))

    def test_can_view_records(self):
        """Право просматривать ТО и рекламации есть только у авторизованных ролей."""
        self.assertTrue(can_view_records(self.manager))
        self.assertTrue(can_view_records(self.client_user))
        self.assertTrue(can_view_records(self.service))
        self.assertFalse(can_view_records(self.no_profile))

    def test_can_add_maintenance(self):
        """Право добавлять ТО есть у клиента, сервиса и менеджера."""
        self.assertTrue(can_add_maintenance(self.manager))
        self.assertTrue(can_add_maintenance(self.client_user))
        self.assertTrue(can_add_maintenance(self.service))
        self.assertFalse(can_add_maintenance(self.no_profile))

    def test_can_add_claim(self):
        """Право добавлять рекламации есть только у сервиса и менеджера."""
        self.assertTrue(can_add_claim(self.manager))
        self.assertTrue(can_add_claim(self.service))
        self.assertFalse(can_add_claim(self.client_user))


# ---------------------------------------------------------------------------
# 3. Авторизация: вход, выход, запрет регистрации
# ---------------------------------------------------------------------------

class AuthTestCase(TestCase):
    """Проверка авторизации и запрета самостоятельной регистрации."""

    def setUp(self):
        """Создаёт пользователя для тестов входа/выхода."""
        self.user = User.objects.create_user(
            'auth_user', password='correct_pass')
        UserProfile.objects.create(user=self.user, role='client')

    def test_login_page_accessible(self):
        """Страница входа отдаётся гостю с кодом 200."""
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)

    def test_login_correct_credentials(self):
        """Вход с правильными данными выполняет редирект."""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'auth_user',
            'password': 'correct_pass',
        })
        self.assertEqual(response.status_code, 302)

    def test_login_wrong_password(self):
        """Вход с неверным паролем возвращает форму с ошибкой (200)."""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'auth_user',
            'password': 'wrong_pass',
        })
        self.assertEqual(response.status_code, 200)

    def test_login_nonexistent_user(self):
        """Вход с несуществующим логином возвращает форму с ошибкой (200)."""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'nobody',
            'password': 'x',
        })
        self.assertEqual(response.status_code, 200)

    def test_logout_redirects(self):
        """Выход выполняет редирект на главную страницу."""
        self.client.login(username='auth_user', password='correct_pass')
        response = self.client.post(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)

    def test_no_registration_url(self):
        """URL регистрации /accounts/register/ не существует."""
        response = self.client.get('/accounts/register/')
        self.assertEqual(response.status_code, 404)

    def test_no_signup_url(self):
        """URL /signup/ не существует."""
        response = self.client.get('/signup/')
        self.assertEqual(response.status_code, 404)

    def test_authenticated_user_redirected_from_login(self):
        """Авторизованный пользователь редиректируется со страницы входа."""
        self.client.login(username='auth_user', password='correct_pass')
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 302)


# ---------------------------------------------------------------------------
# 4. Главная страница и поиск по заводскому номеру
# ---------------------------------------------------------------------------

class HomeSearchTestCase(TestCase):
    """Проверка главной страницы и поиска по заводскому номеру."""

    def setUp(self):
        """Создаёт справочники, пользователей и машины для тестов поиска."""
        self.refs = _make_refs()
        self.manager = User.objects.create_user('hs_manager', password='x')
        UserProfile.objects.create(user=self.manager, role='manager')
        self.client_user = User.objects.create_user('hs_client', password='x')
        UserProfile.objects.create(user=self.client_user, role='client')

        self.machine = _make_machine(
            'ПОИ-001', self.refs, self.client_user, self.manager)
        self.other_machine = _make_machine(
            'ПОИ-002', self.refs, self.manager, self.manager)

    def test_home_page_accessible_for_guest(self):
        """Главная страница открывается для гостя (200)."""
        response = self.client.get(reverse('accounts:home'))
        self.assertEqual(response.status_code, 200)

    def test_home_page_has_search_form(self):
        """Главная страница содержит форму поиска."""
        response = self.client.get(reverse('accounts:home'))
        self.assertContains(response, 'factory_number')

    def test_search_by_exact_factory_number_guest(self):
        """Гость может найти машину по точному заводскому номеру."""
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': 'ПОИ-001'})
        self.assertContains(response, 'ПОИ-001')
        self.assertContains(response, 'Аппарель')

    def test_search_guest_sees_limited_fields(self):
        """Гость не видит поля с договором поставки и клиентом."""
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': 'ПОИ-001'})
        self.assertNotContains(response, 'ДП-ПОИ-001')

    def test_search_authenticated_sees_full_fields(self):
        """Авторизованный пользователь видит полные данные машины."""
        self.client.login(username='hs_manager', password='x')
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': 'ПОИ-001'})
        self.assertContains(response, 'ДП-ПОИ-001')

    def test_search_not_found(self):
        """Поиск несуществующего номера возвращает сообщение о ненахождении."""
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': 'НЕСУЩЕСТВУЮЩИЙ'})
        self.assertContains(response, 'не найдена')

    def test_search_empty_number(self):
        """Поиск с пустым полем не показывает карточку машины."""
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': ''})
        # При пустом запросе машина не найдена — её номер не должен появляться
        self.assertNotContains(response, 'Результат поиска: машина')

    def test_search_case_sensitive(self):
        """Поиск регистрозависим: строчные буквы не находят номер в верхнем регистре."""
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': 'пои-001'})
        # Машина не найдена — её номер не отображается в заголовке карточки
        self.assertNotContains(response, 'Результат поиска: машина ПОИ-001')

    def test_client_cannot_find_other_machine(self):
        """Клиент не получает данные о чужой машине через поиск."""
        self.client.login(username='hs_client', password='x')
        response = self.client.get(
            reverse('accounts:home'), {'factory_number': 'ПОИ-002'})
        # Клиент не видит чужую машину, поиск возвращает «не найдена»
        self.assertNotContains(response, 'Результат поиска: машина ПОИ-002')

    def test_home_guest_shows_login_link(self):
        """Гость видит ссылку «Войти» на главной странице."""
        response = self.client.get(reverse('accounts:home'))
        self.assertContains(response, 'Войти')

    def test_home_authenticated_shows_sections(self):
        """Авторизованный пользователь видит ссылки на разделы."""
        self.client.login(username='hs_manager', password='x')
        response = self.client.get(reverse('accounts:home'))
        self.assertContains(response, 'Технические данные')
        self.assertContains(response, 'Техническое обслуживание')
