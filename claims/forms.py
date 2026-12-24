from django import forms

from .models import Claim


class ClaimForm(forms.ModelForm):
    """Форма добавления и редактирования рекламации."""

    class Meta:
        model = Claim
        fields = (
            'machine',
            'failure_date',
            'operating_hours',
            'failure_node',
            'failure_description',
            'recovery_method',
            'used_spare_parts',
            'recovery_date',
        )
        # service_company заполняется автоматически из машины в представлении.

    def __init__(self, *args, machines=None, **kwargs):
        """Ограничивает выбор машины машинами, доступными пользователю."""
        super().__init__(*args, **kwargs)
        if machines is not None:
            self.fields['machine'].queryset = machines
        # Поле даты восстановления необязательно: ремонт может быть не завершён.
        self.fields['recovery_date'].required = False
