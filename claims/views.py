from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render

from accounts.permissions import can_add_claim, user_machines
from .forms import ClaimForm
from .models import Claim


@login_required
def claim_list(request):
    """Список рекламаций по машинам, доступным текущему пользователю."""
    claims = Claim.objects.filter(
        machine__in=user_machines(request.user),
    ).select_related('machine', 'failure_node', 'recovery_method')
    return render(request, 'claims/claim_list.html', {
        'claim_list': claims,
        'can_add': can_add_claim(request.user),
        'section': 'claims',
    })


@login_required
def claim_create(request):
    """Добавление рекламации.

    Доступно сервисной организации и менеджеру; машина записи
    ограничивается машинами, закреплёнными за текущим пользователем.
    """
    if not can_add_claim(request.user):
        raise PermissionDenied('Добавление рекламаций вам недоступно.')
    machines = user_machines(request.user)
    form = ClaimForm(request.POST or None, machines=machines)
    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)
        if not machines.filter(pk=record.machine_id).exists():
            raise PermissionDenied('Эта машина вам недоступна.')
        record.save()
        return redirect('claims:list')
    return render(request, 'claims/claim_form.html', {
        'form': form,
        'title': 'Новая рекламация',
        'section': 'claims',
    })
