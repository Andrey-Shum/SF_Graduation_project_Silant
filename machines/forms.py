from django import forms

from .models import Machine


class MachineForm(forms.ModelForm):
    """Форма создания и редактирования машины."""

    class Meta:
        model = Machine
        fields = '__all__'
