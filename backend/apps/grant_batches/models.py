import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


def new_batch_no():
    return f"GB{timezone.now():%Y%m%d}{uuid.uuid4().hex[:10].upper()}"


class GrantBatch(models.Model):
    class Status(models.TextChoices):
        PREVIEWED = "previewed", "已预览"
        EXECUTING = "executing", "执行中"
        COMPLETED = "completed", "已完成"
        PARTIALLY_FAILED = "partially_failed", "部分失败"
        REVOKED = "revoked", "已撤销"

    batch_no = models.CharField(max_length=32, unique=True, default=new_batch_no, editable=False)
    name = models.CharField(max_length=120)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PREVIEWED)
    idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    source_filename = models.CharField(max_length=255)
    source_digest = models.CharField(max_length=64)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(null=True, blank=True)
    claim_window_seconds = models.PositiveIntegerField(default=180 * 24 * 60 * 60)
    total_rows = models.PositiveIntegerField(default=0)
    valid_rows = models.PositiveIntegerField(default=0)
    invalid_rows = models.PositiveIntegerField(default=0)
    conflict_rows = models.PositiveIntegerField(default=0)
    duplicate_rows = models.PositiveIntegerField(default=0)
    granted_count = models.PositiveIntegerField(default=0)
    pending_claim_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="created_grant_batches",
        on_delete=models.PROTECT,
    )
    executed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="executed_grant_batches",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    executed_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="revoked_grant_batches",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoke_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=("status", "created_at"), name="batch_status_created")]


class GrantBatchCourse(models.Model):
    batch = models.ForeignKey(GrantBatch, related_name="batch_courses", on_delete=models.PROTECT)
    course = models.ForeignKey("catalog.Course", related_name="grant_batch_courses", on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("batch", "course"), name="unique_batch_course")]


class GrantBatchRow(models.Model):
    class Status(models.TextChoices):
        READY = "ready", "可执行"
        INVALID = "invalid", "格式错误"
        CONFLICT = "conflict", "身份冲突"
        DUPLICATE = "duplicate", "文件重复"
        GRANTED = "granted", "已开通"
        PENDING_CLAIM = "pending_claim", "待认领"
        FAILED = "failed", "执行失败"
        REVOKED = "revoked", "已撤销"

    class NotificationStatus(models.TextChoices):
        NOT_REQUIRED = "not_required", "无需通知"
        PENDING = "pending", "待发送"

    batch = models.ForeignKey(GrantBatch, related_name="rows", on_delete=models.PROTECT)
    row_number = models.PositiveIntegerField()
    display_name = models.CharField(max_length=30, blank=True)
    phone_normalized = models.CharField(max_length=32, blank=True)
    email_normalized = models.CharField(max_length=254, blank=True)
    matched_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="matched_grant_batch_rows",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.READY)
    error_code = models.CharField(max_length=64, blank=True)
    error_message = models.CharField(max_length=255, blank=True)
    notification_status = models.CharField(
        max_length=16,
        choices=NotificationStatus.choices,
        default=NotificationStatus.NOT_REQUIRED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("batch", "row_number"), name="unique_batch_row_number")]
        indexes = [models.Index(fields=("batch", "status"), name="batch_row_status")]


class GrantBatchGrant(models.Model):
    batch_row = models.ForeignKey(GrantBatchRow, related_name="batch_grants", on_delete=models.PROTECT)
    course = models.ForeignKey("catalog.Course", related_name="batch_grants", on_delete=models.PROTECT)
    identity_type = models.CharField(max_length=16)
    course_grant = models.ForeignKey(
        "entitlements.CourseGrant",
        related_name="batch_grants",
        on_delete=models.PROTECT,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("batch_row", "course", "identity_type"),
                name="unique_batch_row_course_identity",
            )
        ]
