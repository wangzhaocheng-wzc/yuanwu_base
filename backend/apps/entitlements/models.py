from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class PendingIdentity(models.Model):
    class Type(models.TextChoices):
        EMAIL = "email", "邮箱"
        PHONE = "phone", "手机号"

    identity_type = models.CharField(max_length=16, choices=Type.choices)
    normalized_value = models.CharField(max_length=254)
    expires_at = models.DateTimeField()
    claimed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="claimed_pending_identities",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    claimed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(
                fields=("identity_type", "normalized_value", "claimed_at"),
                name="pending_identity_lookup",
            )
        ]


class CourseGrantQuerySet(models.QuerySet):
    def effective(self, at=None):
        at = at or timezone.now()
        return self.filter(
            status=CourseGrant.Status.ACTIVE,
            user__isnull=False,
            valid_from__lte=at,
        ).filter(Q(valid_until__isnull=True) | Q(valid_until__gt=at))


class CourseGrant(models.Model):
    class Source(models.TextChoices):
        WEBSITE = "website", "网站支付"
        FREE = "free", "免费领取"
        LIVE_BATCH = "live_batch", "批量开课"
        ADMIN = "admin", "管理员赠送"

    class Status(models.TextChoices):
        PENDING = "pending", "待认领"
        ACTIVE = "active", "有效"
        REVOKED = "revoked", "已撤销"
        EXPIRED = "expired", "已过期"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="course_grants",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    course = models.ForeignKey(
        "catalog.Course",
        related_name="course_grants",
        on_delete=models.PROTECT,
    )
    pending_identity = models.ForeignKey(
        PendingIdentity,
        related_name="course_grants",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    source_type = models.CharField(max_length=32, choices=Source.choices)
    source_reference = models.CharField(max_length=128)
    idempotency_key = models.CharField(max_length=191, unique=True)
    claim_window_seconds = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=Status.choices)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(null=True, blank=True)
    claimed_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_reason = models.CharField(max_length=255, blank=True)
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="operated_course_grants",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CourseGrantQuerySet.as_manager()

    class Meta:
        indexes = [
            models.Index(fields=("user", "course", "status"), name="grant_user_course_status"),
            models.Index(fields=("pending_identity", "status"), name="grant_pending_status"),
        ]
        constraints = [
            models.CheckConstraint(
                check=(Q(user__isnull=False, pending_identity__isnull=True) | Q(user__isnull=True, pending_identity__isnull=False)),
                name="grant_has_one_owner",
            ),
            models.CheckConstraint(
                check=~Q(status="pending") | Q(user__isnull=True, pending_identity__isnull=False),
                name="pending_grant_has_pending_identity",
            ),
            models.CheckConstraint(
                check=~Q(status="active") | Q(user__isnull=False, pending_identity__isnull=True),
                name="active_grant_has_user",
            ),
        ]
