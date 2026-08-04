from django.conf import settings
from django.db import models
from django.db.models import Q


class Order(models.Model):
    class Type(models.TextChoices):
        FREE = "free", "免费领取"
        PAID = "paid", "付费购买"

    class Status(models.TextChoices):
        CREATED = "created", "已创建"
        PENDING_PAYMENT = "pending_payment", "待支付"
        PAID = "paid", "已支付/已开通"
        CLOSED = "closed", "已关闭"
        CANCELLED = "cancelled", "已取消"
        REFUND_PENDING = "refund_pending", "退款中"
        REFUNDED = "refunded", "已退款"

    order_no = models.CharField(max_length=48, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="course_orders",
        on_delete=models.PROTECT,
    )
    course = models.ForeignKey(
        "catalog.Course",
        related_name="orders",
        on_delete=models.PROTECT,
    )
    order_type = models.CharField(max_length=16, choices=Type.choices)
    currency = models.CharField(max_length=8, default="CNY")
    amount_fen = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=24, choices=Status.choices)
    idempotency_key = models.CharField(max_length=191, unique=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=("user", "status", "created_at"), name="order_user_status_created"),
            models.Index(fields=("course", "status"), name="order_course_status"),
        ]
        constraints = [
            models.CheckConstraint(
                check=Q(amount_fen__gte=0),
                name="order_amount_not_negative",
            ),
            models.CheckConstraint(
                check=~Q(order_type="free") | Q(amount_fen=0),
                name="free_order_has_zero_amount",
            ),
        ]
