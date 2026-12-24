from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    # Главная страница проекта.
    path('', views.home, name='home'),
    # Вход по логину и паролю.
    path(
        'login/',
        LoginView.as_view(
            template_name='registration/login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    # Выход из аккаунта (POST-запрос с CSRF-токеном).
    path('logout/', LogoutView.as_view(), name='logout'),
]
