from django.shortcuts import render


def home(request):
    """Главная страница проекта «Силант»."""
    return render(request, 'home.html')
