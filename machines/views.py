from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import (
    can_view_records,
    is_manager,
    machine_access_allowed,
    manager_required,
    user_machines,
)
from .forms import MachineForm
from .models import Machine


def machine_list(request):
    """Список машин, доступных текущему пользователю.

    Гость получает общий список с ограниченным набором данных,
    роли клиента и сервисной организации — только закреплённые машины.
    """
    machines = user_machines(request.user).select_related(
        'technique_model',
        'engine_model',
        'client',
        'service_company',
    )
    return render(request, 'machines/machine_list.html', {
        'machines': machines,
        'is_manager': is_manager(request.user),
    })


def machine_detail(request, pk):
    """Карточка машины с разграничением объёма данных.

    Гостю доступны только технические данные машины; записи ТО и
    рекламаций передаются в шаблон исключительно для авторизованных
    пользователей с доступом к этой машине.
    """
    machine = get_object_or_404(Machine, pk=pk)
    if not machine_access_allowed(request.user, machine):
        return redirect('accounts:login')
    context = {
        'machine': machine,
        'is_manager': is_manager(request.user),
    }
    if can_view_records(request.user):
        context['maintenance_list'] = machine.maintenance.select_related(
            'maintenance_type',
            'service_organization',
            'service_company',
        )
        context['claim_list'] = machine.claims.select_related(
            'failure_node',
            'recovery_method',
        )
    return render(request, 'machines/machine_detail.html', context)


@login_required
@manager_required
def machine_create(request):
    """Создание машины — доступно только менеджеру."""
    form = MachineForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        machine = form.save()
        return redirect('machines:detail', pk=machine.pk)
    return render(request, 'machines/machine_form.html', {
        'form': form,
        'title': 'Новая машина',
    })


@login_required
@manager_required
def machine_update(request, pk):
    """Редактирование машины — доступно только менеджеру."""
    machine = get_object_or_404(Machine, pk=pk)
    form = MachineForm(request.POST or None, instance=machine)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('machines:detail', pk=machine.pk)
    return render(request, 'machines/machine_form.html', {
        'form': form,
        'title': f'Редактирование машины {machine}',
    })
