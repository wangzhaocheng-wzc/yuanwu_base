import django.db.models.deletion
from django.db import migrations, models
from django.utils import timezone


def migrate_existing_identities(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    AccountIdentity = apps.get_model("accounts", "AccountIdentity")
    now = timezone.now()
    identities = []
    for user in User.objects.all().iterator():
        if user.email:
            identities.append(
                AccountIdentity(
                    user_id=user.id,
                    identity_type="email",
                    normalized_value=user.email.strip().lower(),
                    verified_at=now,
                    is_primary=True,
                )
            )
        if user.phone:
            phone = "".join(character for character in user.phone if character.isdigit() or character == "+")
            if not phone.startswith("+") and len(phone) == 11:
                phone = f"+86{phone}"
            identities.append(
                AccountIdentity(
                    user_id=user.id,
                    identity_type="phone",
                    normalized_value=phone,
                    verified_at=now,
                    is_primary=True,
                )
            )
    AccountIdentity.objects.bulk_create(identities, ignore_conflicts=True)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="AccountIdentity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("identity_type", models.CharField(choices=[("email", "邮箱"), ("phone", "手机号"), ("google", "Google")], max_length=16)),
                ("normalized_value", models.CharField(max_length=254)),
                ("verified_at", models.DateTimeField(blank=True, null=True)),
                ("is_primary", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="identities", to="accounts.user")),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("identity_type", "normalized_value"), name="unique_account_identity")],
            },
        ),
        migrations.CreateModel(
            name="IdentityVerificationChallenge",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("identity_type", models.CharField(choices=[("email", "邮箱"), ("phone", "手机号"), ("google", "Google")], max_length=16)),
                ("normalized_value", models.CharField(max_length=254)),
                ("code_hash", models.CharField(max_length=128)),
                ("expires_at", models.DateTimeField()),
                ("attempts", models.PositiveSmallIntegerField(default=0)),
                ("used_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="identity_challenges", to="accounts.user")),
            ],
        ),
        migrations.RunPython(migrate_existing_identities, migrations.RunPython.noop),
    ]
