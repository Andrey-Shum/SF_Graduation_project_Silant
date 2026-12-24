from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from accounts.permissions import can_add_maintenance, user_machines
from machines.models import Machine
from .forms import MaintenanceForm
from .models import Maintenance


@login_required
def maintenance_list(request):
    """Список записей ТО по машинам, доступным текущему пользователю."""
    records = Maintenance.objects.filter(
        machine__in=user_machines(request.user),
    ).select_related(
        'machine',
        'maintenance_type',
        'service_organization',
        'service_company',
    )
    return render(request, 'maintenance/maintenance_list.html', {
        'maintenance_list': records,
        'can_add': can_add_maintenance(request.user),
        'section': 'maintenance',
    })


@login_required
def maintenance_create(request):
    """Добавление записи ТО.

    Доступно клиенту, сервисной организации и менеджеру; машина записи
    ограничивается машинами, закреплёнными за текущим пользователем.
    """
    if not can_add_maintenance(request.user):
        raise PermissionDenied('Добавление записей ТО вам недоступно.')
    machines = user_machines(request.user)
    form = MaintenanceForm(request.POST or None, machines=machines)
    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)
        if not machines.filter(pk=record.machine_id).exists():
            raise PermissionDenied('Эта машина вам недоступна.')
        record.service_organization = request.user
        record.service_company = Machine.objects.get(
            pk=record.machine_id
        ).service_company
        record.save()
        return redirect('maintenance:list')
    return render(request, 'maintenance/maintenance_form.html', {
        'form': form,
        'title': 'Новая запись ТО',
        'section': 'maintenance',
    })
