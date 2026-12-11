from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("providers", "0004_cataloguesynclease")]

    operations = [
        migrations.AddField(
            model_name="provider",
            name="is_dynamic_pilot_record",
            field=models.BooleanField(db_default=False, default=False, editable=False),
        ),
    ]
