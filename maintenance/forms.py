from django import forms

from .models import Maintenance


class MaintenanceForm(forms.ModelForm):
    """Форма добавления записи технического обслуживания."""

    class Meta:
        model = Maintenance
        fields = (
            'machine',
            'maintenance_type',
            'maintenance_date',
            'operating_hours',
            'order_number',
            'order_date',
        )

    def __init__(self, *args, machines=None, **kwargs):
        """Ограничивает выбор машины машинами, доступными пользователю."""
        super().__init__(*args, **kwargs)
        if machines is not None:
            self.fields['machine'].queryset = machines
