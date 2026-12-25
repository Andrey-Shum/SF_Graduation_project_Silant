from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import (
    can_add_maintenance,
    is_manager,
    machine_access_allowed,
    manager_required,
    user_machines,
)

from .filters import MaintenanceFilter
from .forms import MaintenanceForm
from .models import Maintenance


def _available_record(request, pk):
    """Возвращает запись ТО, если пользователь имеет доступ к её машине."""

    record = get_object_or_404(
        Maintenance.objects.select_related(
            'machine',
            'maintenance_type',
            'service_organization',
            'service_company',
        ),
        pk=pk,
    )

    if not machine_access_allowed(request.user, record.machine):
        return None

    return record


@login_required
def maintenance_list(request):
    """Список записей ТО, доступных текущему пользователю."""

    base_qs = Maintenance.objects.filter(
        machine__in=user_machines(request.user),
    ).select_related(
        'machine',
        'maintenance_type',
        'service_organization',
        'service_company',
    ).order_by('-maintenance_date')

    maintenance_filter = MaintenanceFilter(
        request.GET or None,
        queryset=base_qs,
    )

    return render(request, 'maintenance/maintenance_list.html', {
        'maintenance_list': maintenance_filter.qs,
        'can_add': can_add_maintenance(request.user),
        'is_manager': is_manager(request.user),
        'filter': maintenance_filter,
        'section': 'maintenance',
    })


@login_required
def maintenance_detail(request, pk):
    """Страница подробной информации о записи ТО."""

    record = _available_record(request, pk)

    if record is None:
        return redirect('accounts:login')

    return render(request, 'maintenance/maintenance_detail.html', {
        'record': record,
        'is_manager': is_manager(request.user),
        'section': 'maintenance',
    })


@login_required
def maintenance_create(request):
    """Добавление записи ТО для доступной пользователю машины."""

    if not can_add_maintenance(request.user):
        raise PermissionDenied(
            'Добавление записей ТО вам недоступно.'
        )

    machines = user_machines(request.user)

    form = MaintenanceForm(
        request.POST or None,
        machines=machines,
    )

    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)

        if not machines.filter(pk=record.machine_id).exists():
            raise PermissionDenied('Эта машина вам недоступна.')

        # Сервисная компания определяется по выбранной машине.
        record.service_company = record.machine.service_company

        # Если организацию не указали, используем сервисную компанию машины.
        if not record.service_organization_id:
            record.service_organization = record.machine.service_company

        record.save()

        return redirect(
            'maintenance:detail',
            pk=record.pk,
        )

    return render(request, 'maintenance/maintenance_form.html', {
        'form': form,
        'title': 'Новая запись ТО',
        'section': 'maintenance',
    })


@login_required
@manager_required
def maintenance_update(request, pk):
    """Редактирование записи ТО — только для менеджера."""

    record = get_object_or_404(
        Maintenance.objects.select_related('machine'),
        pk=pk,
    )

    form = MaintenanceForm(
        request.POST or None,
        instance=record,
        machines=user_machines(request.user),
    )

    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)

        # При изменении машины обновляем её сервисную компанию.
        record.service_company = record.machine.service_company

        # Если организация не указана, используем компанию машины.
        if not record.service_organization_id:
            record.service_organization = record.machine.service_company

        record.save()

        return redirect(
            'maintenance:detail',
            pk=record.pk,
        )

    return render(request, 'maintenance/maintenance_form.html', {
        'form': form,
        'title': f'Редактирование записи ТО {record}',
        'section': 'maintenance',
    })


@login_required
@manager_required
def maintenance_delete(request, pk):
    """Удаление записи ТО — только для менеджера."""

    record = get_object_or_404(Maintenance, pk=pk)

    if request.method == 'POST':
        record.delete()
        return redirect('maintenance:list')

    return redirect(
        'maintenance:detail',
        pk=record.pk,
    )
