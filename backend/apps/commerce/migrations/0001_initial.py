import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("catalog", "0003_seed_workbuddy_course"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("order_no", models.CharField(max_length=48, unique=True)),
                ("order_type", models.CharField(choices=[("free", "免费领取"), ("paid", "付费购买")], max_length=16)),
                ("currency", models.CharField(default="CNY", max_length=8)),
                ("amount_fen", models.PositiveIntegerField(default=0)),
                ("status", models.CharField(choices=[("created", "已创建"), ("pending_payment", "待支付"), ("paid", "已支付/已开通"), ("closed", "已关闭"), ("cancelled", "已取消"), ("refund_pending", "退款中"), ("refunded", "已退款")], max_length=24)),
                ("idempotency_key", models.CharField(max_length=191, unique=True)),
                ("expires_at", models.DateTimeField(blank=True, null=True)),
                ("paid_at", models.DateTimeField(blank=True, null=True)),
                ("closed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="orders", to="catalog.course")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="course_orders", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "indexes": [models.Index(fields=["user", "status", "created_at"], name="order_user_status_created"), models.Index(fields=["course", "status"], name="order_course_status")],
                "constraints": [
                    models.CheckConstraint(check=Q(amount_fen__gte=0), name="order_amount_not_negative"),
                    models.CheckConstraint(check=~Q(order_type="free") | Q(amount_fen=0), name="free_order_has_zero_amount"),
                ],
            },
        )
    ]
