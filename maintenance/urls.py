from django.urls import path

from . import views

app_name = 'maintenance'

urlpatterns = [
    # Список записей ТО, доступных текущему пользователю.
    path('', views.maintenance_list, name='list'),
    # Добавление записи ТО.
    path('create/', views.maintenance_create, name='create'),
    # Страница записи ТО.
    path('<int:pk>/', views.maintenance_detail, name='detail'),
    # Редактирование записи ТО (только менеджер).
    path('<int:pk>/edit/', views.maintenance_update, name='update'),
    # Удаление записи ТО (только менеджер).
    path('<int:pk>/delete/', views.maintenance_delete, name='delete'),
]
