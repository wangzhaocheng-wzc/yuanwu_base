from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):
    dependencies = [("entitlements", "0001_initial")]

    operations = [
        migrations.AddConstraint(
            model_name="coursegrant",
            constraint=models.CheckConstraint(
                check=~Q(status="pending") | Q(user__isnull=True, pending_identity__isnull=False),
                name="pending_grant_has_pending_identity",
            ),
        ),
        migrations.AddConstraint(
            model_name="coursegrant",
            constraint=models.CheckConstraint(
                check=~Q(status="active") | Q(user__isnull=False, pending_identity__isnull=True),
                name="active_grant_has_user",
            ),
        ),
    ]
