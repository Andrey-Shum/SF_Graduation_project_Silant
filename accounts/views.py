from django.shortcuts import render

from accounts.permissions import user_machines
from machines.forms import MachineSearchForm


def home(request):
    """Главная страница проекта «Силант» с поиском машины.

    Поиск выполняется по точному заводскому номеру без авторизации.
    Гость получает только поля 1–10 сущности Machine; авторизованные
    роли — расширенный набор данных по доступным им машинам.
    """
    form = MachineSearchForm(request.GET or None)
    machine = None
    searched = False
    # Поиск выполняется только для корректно заполненной формы
    # и непустого заводского номера.
    if 'factory_number' in request.GET and form.is_valid():
        factory_number = form.cleaned_data['factory_number'].strip()
        if factory_number:
            searched = True
            machine = user_machines(request.user).select_related(
                'technique_model',
                'engine_model',
                'transmission_model',
                'drive_axle_model',
                'steering_axle_model',
                'client',
                'service_company',
            ).filter(factory_number=factory_number).first()
    return render(request, 'home.html', {
        'form': form,
        'machine': machine,
        'searched': searched,
        'can_view_full_data': request.user.is_authenticated,
    })
