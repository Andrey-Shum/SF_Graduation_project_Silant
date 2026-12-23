"""
Конфигурация URL-маршрутов проекта Silant.

Список `urlpatterns` связывает маршруты с представлениями.
Подробности: https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Административная панель Django.
    path('admin/', admin.site.urls),
    # Маршруты приложения accounts — пользователи (в том числе главная страница).
    path('', include('accounts.urls')),
    # Маршруты приложения machines — машины.
    path('machines/', include('machines.urls')),
    # Маршруты приложения maintenance — техническое обслуживание.
    path('maintenance/', include('maintenance.urls')),
    # Маршруты приложения claims — рекламации.
    path('claims/', include('claims.urls')),
    # Маршруты приложения references — справочники.
    path('references/', include('references.urls')),
]

# Раздача медиафайлов в режиме разработки.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
