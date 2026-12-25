
from django.urls import path

from . import views

app_name = 'references'

urlpatterns = [
    path('', views.reference_list, name='list'),
    path('create/', views.reference_create, name='create'),
    path('<int:pk>/edit/', views.reference_update, name='update'),
    path('<int:pk>/delete/', views.reference_delete, name='delete'),
]
