
from django import forms

from .models import Reference


class ReferenceForm(forms.ModelForm):
    """Форма создания и редактирования значения справочника."""

    class Meta:
        model = Reference
        fields = ('entity', 'name', 'description')
        labels = {
            'entity': 'Название сущности',
            'name': 'Название значения',
            'description': 'Описание',
        }
        widgets = {
            'entity': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например, Модель техники',
            }),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Название значения',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
            }),
        }
