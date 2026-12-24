from django.urls import path

from . import views

app_name = 'claims'

urlpatterns = [
    # Список рекламаций, доступных текущему пользователю.
    path('', views.claim_list, name='list'),
    # Добавление рекламации.
    path('create/', views.claim_create, name='create'),
]
