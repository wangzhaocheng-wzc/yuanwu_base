from django.db import migrations
from django.utils import timezone


def audit_existing_identities(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    AccountIdentity = apps.get_model("accounts", "AccountIdentity")
    now = timezone.now()
    missing = []
    conflicts = 0

    for user in User.objects.all().iterator():
        expected = []
        if user.email:
            expected.append(("email", user.email.strip().lower()))
        if user.phone:
            phone = "".join(character for character in user.phone if character.isdigit() or character == "+")
            if not phone.startswith("+") and len(phone) == 11:
                phone = f"+86{phone}"
            expected.append(("phone", phone))

        for identity_type, normalized_value in expected:
            identity = AccountIdentity.objects.filter(
                identity_type=identity_type,
                normalized_value=normalized_value,
            ).first()
            if identity and identity.user_id != user.id:
                conflicts += 1
            elif not identity:
                missing.append(
                    AccountIdentity(
                        user_id=user.id,
                        identity_type=identity_type,
                        normalized_value=normalized_value,
                        verified_at=now,
                        is_primary=True,
                    )
                )

    if conflicts:
        raise RuntimeError(
            f"检测到 {conflicts} 个归一化身份冲突；迁移已停止，请人工核验账号后重试。"
        )
    AccountIdentity.objects.bulk_create(missing)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_identity_models")]
    operations = [migrations.RunPython(audit_existing_identities, migrations.RunPython.noop)]
