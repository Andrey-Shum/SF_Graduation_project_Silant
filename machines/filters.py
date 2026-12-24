import django_filters

from references.models import Reference
from .models import Machine


def _ref_qs(entity):
    """Возвращает queryset значений справочника для заданной категории."""
    return Reference.objects.filter(entity=entity)


class MachineFilter(django_filters.FilterSet):
    """Фильтр таблицы машин.

    Фильтрует по моделям агрегатов и заводскому номеру.
    Значения справочников ограничены нужными категориями.
    """

    factory_number = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Заводской номер',
    )
    technique_model = django_filters.ModelChoiceFilter(
        queryset=_ref_qs('Модель техники'),
        label='Модель техники',
        empty_label='Все',
    )
    engine_model = django_filters.ModelChoiceFilter(
        queryset=_ref_qs('Модель двигателя'),
        label='Модель двигателя',
        empty_label='Все',
    )
    transmission_model = django_filters.ModelChoiceFilter(
        queryset=_ref_qs('Модель трансмиссии'),
        label='Модель трансмиссии',
        empty_label='Все',
    )
    drive_axle_model = django_filters.ModelChoiceFilter(
        queryset=_ref_qs('Модель ведущего моста'),
        label='Модель ведущего моста',
        empty_label='Все',
    )
    steering_axle_model = django_filters.ModelChoiceFilter(
        queryset=_ref_qs('Модель управляемого моста'),
        label='Модель управляемого моста',
        empty_label='Все',
    )

    class Meta:
        model = Machine
        fields = [
            'factory_number',
            'technique_model',
            'engine_model',
            'transmission_model',
            'drive_axle_model',
            'steering_axle_model',
        ]
