from django.urls import path

from . import views

app_name = 'claims'

urlpatterns = [
    # Список рекламаций, доступных текущему пользователю.
    path('', views.claim_list, name='list'),
    # Добавление рекламации.
    path('create/', views.claim_create, name='create'),
    # Страница рекламации.
    path('<int:pk>/', views.claim_detail, name='detail'),
    # Редактирование рекламации (только менеджер).
    path('<int:pk>/edit/', views.claim_update, name='update'),
    # Удаление рекламации (только менеджер).
    path('<int:pk>/delete/', views.claim_delete, name='delete'),
]
