import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def fill_service_company_from_machine(apps, schema_editor):
    """Переносит сервисную компанию из машины в каждую существующую рекламацию.

    Для новых баз без рекламаций функция ничего не делает.
    Для баз с рекламациями берёт machine.service_company и записывает в
    claim.service_company, чтобы не потерять данные и не привязывать
    всё к произвольному пользователю с pk=1.
    """
    Claim = apps.get_model('claims', 'Claim')
    for claim in Claim.objects.select_related('machine').all():
        claim.service_company = claim.machine.service_company
        claim.save(update_fields=['service_company'])


class Migration(migrations.Migration):

    dependencies = [
        ('claims', '0002_alter_claim_recovery_date'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # Шаг 1: добавляем поле как nullable, чтобы существующие строки
        # не требовали немедленного значения.
        migrations.AddField(
            model_name='claim',
            name='service_company',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='claim_service_companies',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Сервисная компания',
            ),
        ),
        # Шаг 2: заполняем поле реальными данными из связанной машины.
        migrations.RunPython(
            fill_service_company_from_machine,
            reverse_code=migrations.RunPython.noop,
        ),
        # Шаг 3: снимаем null=True — поле становится обязательным.
        migrations.AlterField(
            model_name='claim',
            name='service_company',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='claim_service_companies',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Сервисная компания',
            ),
        ),
    ]
