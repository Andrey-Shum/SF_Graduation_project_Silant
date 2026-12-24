from django import forms

from .models import Machine


class MachineForm(forms.ModelForm):
    """Форма создания и редактирования машины."""

    class Meta:
        model = Machine
        fields = '__all__'


class MachineSearchForm(forms.Form):
    """Форма поиска машины по заводскому номеру."""

    factory_number = forms.CharField(
        max_length=64,
        required=False,
        label='Заводской номер',
        help_text='Введите полный заводской номер машины',
    )
