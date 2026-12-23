"""
Точка входа WSGI для проекта Silant.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Silant.settings')

application = get_wsgi_application()
