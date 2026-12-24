"""
Настройки Django для проекта Silant.

Сгенерировано командой «django-admin startproject».
Дополнительные сведения об этом файле:
https://docs.djangoproject.com/en/5.2/topics/settings/
Полный список настроек и их значений:
https://docs.djangoproject.com/en/5.2/ref/settings/
"""
from pathlib import Path

from decouple import Csv, config

# Базовая директория проекта: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Настройки быстрого старта разработки — не подходят для продакшена.
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
# Секретный ключ и параметры развёртывания загружаются из переменных
# окружения (файл .env), пример заполнения — в файле .env.example.
SECRET_KEY = config('SECRET_KEY')

DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = config(
    'ALLOWED_HOSTS',
    default='localhost,127.0.0.1',
    cast=Csv()
)

# Application definition (Определение приложений)
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Регистрация приложения accounts — пользователи.
    'accounts.apps.AccountsConfig',
    # Регистрация приложения machines — машины.
    'machines.apps.MachinesConfig',
    # Регистрация приложения maintenance — техническое обслуживание.
    'maintenance.apps.MaintenanceConfig',
    # Регистрация приложения claims — рекламации.
    'claims.apps.ClaimsConfig',
    # Регистрация приложения references — справочники.
    'references.apps.ReferencesConfig',
    # Пакет django-filter для фильтрации querysets.
    'django_filters',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'Silant.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # Общие шаблоны проекта хранятся в корневой директории templates.
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # Роль текущего пользователя для интерфейса.
                'accounts.context_processors.user_role',
            ],
        },
    },
]

WSGI_APPLICATION = 'Silant.wsgi.application'

# Database (База данных)
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases
# Локальная разработка ведётся на SQLite.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation (Валидация паролей)
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization (Локализация)
# https://docs.djangoproject.com/en/5.2/topics/i18n/
LANGUAGE_CODE = 'ru-ru'

TIME_ZONE = 'Europe/Moscow'

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images) — статические файлы проекта.
# https://docs.djangoproject.com/en/5.2/howto/static-files/
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Настройки пользовательских медиафайлов.
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type (Тип поля первичного ключа по умолчанию)
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Настройки авторизации.
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'accounts:home'
LOGOUT_REDIRECT_URL = 'accounts:home'
