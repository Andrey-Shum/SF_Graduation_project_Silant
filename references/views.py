
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import is_manager
from .forms import ReferenceForm
from .models import Reference


def manager_required(view):
    """Разрешает выполнение представления только менеджеру."""

    def wrapper(request, *args, **kwargs):
        if not is_manager(request.user):
            raise PermissionDenied(
                'Управление справочниками доступно только менеджеру.'
            )
        return view(request, *args, **kwargs)

    return wrapper


@manager_required
def reference_list(request):
    """Показывает список справочников с поиском и фильтрацией."""

    references = Reference.objects.all()

    search_query = request.GET.get('q', '').strip()
    entity_filter = request.GET.get('entity', '').strip()

    if search_query:
        references = references.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    if entity_filter:
        references = references.filter(entity=entity_filter)

    entities = (
        Reference.objects.order_by('entity')
        .values_list('entity', flat=True)
        .distinct()
    )

    return render(request, 'references/reference_list.html', {
        'references': references,
        'entities': entities,
        'search_query': search_query,
        'entity_filter': entity_filter,
        'section': 'references',
    })


@manager_required
def reference_create(request):
    """Создаёт новое значение справочника."""

    form = ReferenceForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Запись справочника добавлена.')
        return redirect('references:list')

    return render(request, 'references/reference_form.html', {
        'form': form,
        'page_title': 'Добавление значения справочника',
        'section': 'references',
    })


@manager_required
def reference_update(request, pk):
    """Редактирует существующее значение справочника."""

    reference = get_object_or_404(Reference, pk=pk)
    form = ReferenceForm(request.POST or None, instance=reference)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Запись справочника обновлена.')
        return redirect('references:list')

    return render(request, 'references/reference_form.html', {
        'form': form,
        'page_title': 'Редактирование справочника',
        'section': 'references',
    })


@manager_required
def reference_delete(request, pk):
    """Удаляет значение справочника после подтверждения."""

    reference = get_object_or_404(Reference, pk=pk)

    if request.method == 'POST':
        try:
            reference.delete()
        except Exception:
            messages.error(
                request,
                'Не удалось удалить запись: она используется в других данных.'
            )
        else:
            messages.success(request, 'Запись справочника удалена.')

        return redirect('references:list')

    return render(request, 'references/reference_confirm_delete.html', {
        'reference': reference,
        'section': 'references',
    })
