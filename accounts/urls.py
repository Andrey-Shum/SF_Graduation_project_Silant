from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    # Главная страница проекта.
    path('', views.home, name='home'),
]
