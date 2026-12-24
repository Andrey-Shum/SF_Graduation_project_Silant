from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import (
    can_view_records,
    is_manager,
    machine_access_allowed,
    manager_required,
    user_machines,
)
from .filters import MachineFilter
from .forms import MachineForm
from .models import Machine

# Количество машин на странице списка.
MACHINES_PER_PAGE = 10


def machine_list(request):
    """Таблица машин раздела «Технические данные».

    Записи сортируются по дате отгрузки с завода (сначала новые),
    список разбивается на страницы. Гость получает сокращённый набор
    столбцов, роли клиента и сервисной организации — только свои машины.
    Фильтрация выполняется по GET-параметрам; при наличии фильтров
    они сохраняются в URL и совместимы с пагинацией.
    """
    base_qs = user_machines(request.user).select_related(
        'technique_model',
        'engine_model',
        'transmission_model',
        'drive_axle_model',
        'steering_axle_model',
        'client',
        'service_company',
    ).order_by('-shipment_date')
    machine_filter = MachineFilter(request.GET or None, queryset=base_qs)
    paginator = Paginator(machine_filter.qs, MACHINES_PER_PAGE)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'machines/machine_list.html', {
        'page_obj': page,
        'machines': page.object_list,
        'is_manager': is_manager(request.user),
        'filter': machine_filter,
        'section': 'machines',
    })


def machine_detail(request, pk):
    """Страница подробной информации о машине.

    Гостю доступны только поля 1–10 сущности Machine; записи ТО и
    рекламаций передаются в шаблон исключительно для авторизованных
    пользователей с доступом к этой машине.
    """
    machine = get_object_or_404(
        Machine.objects.select_related(
            'technique_model',
            'engine_model',
            'transmission_model',
            'drive_axle_model',
            'steering_axle_model',
            'client',
            'service_company',
        ),
        pk=pk,
    )
    if not machine_access_allowed(request.user, machine):
        return redirect('accounts:login')
    context = {
        'machine': machine,
        'is_manager': is_manager(request.user),
        'section': 'machines',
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
        'section': 'machines',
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
        'section': 'machines',
    })
