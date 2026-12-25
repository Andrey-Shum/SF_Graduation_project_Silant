from django import forms
from django.contrib.auth import get_user_model

from .models import Maintenance

User = get_user_model()


class MaintenanceForm(forms.ModelForm):
    """Форма добавления и редактирования записи ТО."""

    class Meta:
        model = Maintenance
        fields = (
            'machine',
            'maintenance_type',
            'maintenance_date',
            'operating_hours',
            'order_number',
            'order_date',
            'service_organization',
        )

        labels = {
            'machine': 'Машина',
            'maintenance_type': 'Вид ТО',
            'maintenance_date': 'Дата проведения ТО',
            'operating_hours': 'Наработка, моточасы',
            'order_number': 'Номер заказ-наряда',
            'order_date': 'Дата заказ-наряда',
            'service_organization': 'Организация, проводившая ТО',
        }

    def __init__(self, *args, machines=None, **kwargs):
        """Ограничивает выбор машины и сервисной организации."""

        super().__init__(*args, **kwargs)

        if machines is not None:
            self.fields['machine'].queryset = machines

        self.fields['service_organization'].queryset = User.objects.filter(
            profile__role='service'
        )

        # Если организация не выбрана, она будет назначена
        # автоматически из сервисной компании машины.
        self.fields['service_organization'].required = False
