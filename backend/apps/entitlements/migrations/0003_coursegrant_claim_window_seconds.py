from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("entitlements", "0002_grant_state_constraints")]

    operations = [
        migrations.AddField(
            model_name="coursegrant",
            name="claim_window_seconds",
            field=models.PositiveIntegerField(default=0),
        )
    ]
