from django.urls import path

from . import views

app_name = 'maintenance'

urlpatterns = [
    # Список записей ТО, доступных текущему пользователю.
    path('', views.maintenance_list, name='list'),
    # Добавление записи ТО.
    path('create/', views.maintenance_create, name='create'),
]
