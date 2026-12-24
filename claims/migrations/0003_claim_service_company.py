import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('claims', '0002_alter_claim_recovery_date'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # Добавляем поле с временным default=1 для существующих строк,
        # затем убираем default, оставляя поле обязательным.
        migrations.AddField(
            model_name='claim',
            name='service_company',
            field=models.ForeignKey(
                default=1,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='claim_service_companies',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Сервисная компания',
            ),
            preserve_default=False,
        ),
    ]
