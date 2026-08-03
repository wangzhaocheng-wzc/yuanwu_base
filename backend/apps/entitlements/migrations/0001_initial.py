import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models
from django.db.models import Q


def migrate_legacy_enrollments(apps, schema_editor):
    Enrollment = apps.get_model("catalog", "Enrollment")
    CourseGrant = apps.get_model("entitlements", "CourseGrant")
    grants = []
    for enrollment in Enrollment.objects.all().iterator():
        source_reference = enrollment.batch_key or f"enrollment:{enrollment.id}"
        grants.append(
            CourseGrant(
                user_id=enrollment.user_id,
                course_id=enrollment.course_id,
                source_type=enrollment.source,
                source_reference=source_reference,
                idempotency_key=f"legacy-enrollment:{enrollment.id}",
                status="revoked" if enrollment.revoked_at else "active",
                valid_from=enrollment.created_at,
                valid_until=enrollment.valid_until,
                revoked_at=enrollment.revoked_at,
                revoked_reason="由旧版 Enrollment 数据迁移",
                created_at=enrollment.created_at,
            )
        )
    CourseGrant.objects.bulk_create(grants, ignore_conflicts=True)


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("accounts", "0002_identity_models"),
        ("catalog", "0002_course_presentation_fields"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="PendingIdentity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("identity_type", models.CharField(choices=[("email", "邮箱"), ("phone", "手机号")], max_length=16)),
                ("normalized_value", models.CharField(max_length=254)),
                ("expires_at", models.DateTimeField()),
                ("claimed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("claimed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="claimed_pending_identities", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "indexes": [models.Index(fields=["identity_type", "normalized_value", "claimed_at"], name="pending_identity_lookup")],
            },
        ),
        migrations.CreateModel(
            name="CourseGrant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source_type", models.CharField(choices=[("website", "网站支付"), ("free", "免费领取"), ("live_batch", "批量开课"), ("admin", "管理员赠送")], max_length=32)),
                ("source_reference", models.CharField(max_length=128)),
                ("idempotency_key", models.CharField(max_length=191, unique=True)),
                ("status", models.CharField(choices=[("pending", "待认领"), ("active", "有效"), ("revoked", "已撤销"), ("expired", "已过期")], max_length=16)),
                ("valid_from", models.DateTimeField(default=django.utils.timezone.now)),
                ("valid_until", models.DateTimeField(blank=True, null=True)),
                ("claimed_at", models.DateTimeField(blank=True, null=True)),
                ("revoked_at", models.DateTimeField(blank=True, null=True)),
                ("revoked_reason", models.CharField(blank=True, max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="course_grants", to="catalog.course")),
                ("operator", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="operated_course_grants", to=settings.AUTH_USER_MODEL)),
                ("pending_identity", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="course_grants", to="entitlements.pendingidentity")),
                ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="course_grants", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "indexes": [models.Index(fields=["user", "course", "status"], name="grant_user_course_status"), models.Index(fields=["pending_identity", "status"], name="grant_pending_status")],
                "constraints": [
                    models.CheckConstraint(check=Q(("pending_identity__isnull", True), ("user__isnull", False), _connector="AND") | Q(("pending_identity__isnull", False), ("user__isnull", True), _connector="AND"), name="grant_has_one_owner"),
                    models.CheckConstraint(check=~Q(("status", "pending")) | Q(("pending_identity__isnull", False), ("user__isnull", True)), name="pending_grant_has_pending_identity"),
                    models.CheckConstraint(check=~Q(("status", "active")) | Q(("pending_identity__isnull", True), ("user__isnull", False)), name="active_grant_has_user"),
                ],
            },
        ),
        migrations.RunPython(migrate_legacy_enrollments, migrations.RunPython.noop),
    ]
