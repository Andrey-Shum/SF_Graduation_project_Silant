from django.urls import path

from . import views

app_name = 'machines'

urlpatterns = [
    # Список машин, доступных текущему пользователю.
    path('', views.machine_list, name='list'),
    # Карточка машины.
    path('<int:pk>/', views.machine_detail, name='detail'),
    # Создание машины (только менеджер).
    path('create/', views.machine_create, name='create'),
    # Редактирование машины (только менеджер).
    path('<int:pk>/edit/', views.machine_update, name='update'),
]
