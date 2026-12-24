from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import (
    can_add_claim,
    is_manager,
    machine_access_allowed,
    manager_required,
    user_machines,
)
from .filters import ClaimFilter
from .forms import ClaimForm
from .models import Claim


def _available_claim(request, pk):
    """Возвращает рекламацию при наличии доступа к её машине."""
    claim = get_object_or_404(
        Claim.objects.select_related(
            'machine',
            'failure_node',
            'recovery_method',
            'service_company',
        ),
        pk=pk,
    )
    if not machine_access_allowed(request.user, claim.machine):
        return None
    return claim


@login_required
def claim_list(request):
    """Список рекламаций по машинам, доступным текущему пользователю.

    Фильтрация выполняется через GET-параметры, права доступа
    соблюдаются на уровне базового queryset до применения фильтра.
    """
    base_qs = Claim.objects.filter(
        machine__in=user_machines(request.user),
    ).select_related('machine', 'failure_node', 'recovery_method', 'service_company')
    claim_filter = ClaimFilter(request.GET or None, queryset=base_qs)
    return render(request, 'claims/claim_list.html', {
        'claim_list': claim_filter.qs,
        'can_add': can_add_claim(request.user),
        'is_manager': is_manager(request.user),
        'filter': claim_filter,
        'section': 'claims',
    })


@login_required
def claim_detail(request, pk):
    """Страница подробной информации о рекламации."""
    claim = _available_claim(request, pk)
    if claim is None:
        return redirect('accounts:login')
    return render(request, 'claims/claim_detail.html', {
        'claim': claim,
        'is_manager': is_manager(request.user),
        'section': 'claims',
    })


@login_required
def claim_create(request):
    """Добавление рекламации.

    Доступно сервисной организации и менеджеру; машина записи
    ограничивается машинами, закреплёнными за текущим пользователем.
    Дата восстановления может отсутствовать, если ремонт не завершён.
    """
    if not can_add_claim(request.user):
        raise PermissionDenied('Добавление рекламаций вам недоступно.')
    machines = user_machines(request.user)
    form = ClaimForm(request.POST or None, machines=machines)
    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)
        if not machines.filter(pk=record.machine_id).exists():
            raise PermissionDenied('Эта машина вам недоступна.')
        # Сервисная компания берётся из машины, а не от текущего пользователя.
        from machines.models import Machine as MachineModel
        record.service_company = MachineModel.objects.get(
            pk=record.machine_id
        ).service_company
        record.save()
        return redirect('claims:detail', pk=record.pk)
    return render(request, 'claims/claim_form.html', {
        'form': form,
        'title': 'Новая рекламация',
        'section': 'claims',
    })


@login_required
@manager_required
def claim_update(request, pk):
    """Редактирование рекламации — доступно только менеджеру.

    При смене машины сервисная компания автоматически берётся из новой
    машины: пользователь не задаёт её вручную.
    """
    claim = get_object_or_404(Claim, pk=pk)
    form = ClaimForm(
        request.POST or None,
        instance=claim,
        machines=user_machines(request.user),
    )
    if request.method == 'POST' and form.is_valid():
        updated = form.save(commit=False)
        # Синхронизируем service_company с текущей машиной рекламации.
        from machines.models import Machine as MachineModel
        updated.service_company = MachineModel.objects.get(
            pk=updated.machine_id
        ).service_company
        updated.save()
        return redirect('claims:detail', pk=claim.pk)
    return render(request, 'claims/claim_form.html', {
        'form': form,
        'title': f'Редактирование рекламации {claim}',
        'section': 'claims',
    })


@login_required
@manager_required
def claim_delete(request, pk):
    """Удаление рекламации — доступно только менеджеру."""
    claim = get_object_or_404(Claim, pk=pk)
    if request.method == 'POST':
        claim.delete()
        return redirect('claims:list')
    return redirect('claims:detail', pk=claim.pk)
