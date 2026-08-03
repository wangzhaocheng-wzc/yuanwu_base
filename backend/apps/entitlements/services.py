from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.models import AccountIdentity, normalize_identity_value

from .models import CourseGrant, PendingIdentity


def _ensure_idempotent_match(
    grant,
    *,
    course,
    normalized_value,
    identity_type,
    verified_identity,
    source_type,
    source_reference,
    valid_until,
    operator,
    claim_window_seconds,
):
    same_owner = (
        grant.user_id == verified_identity.user_id and grant.pending_identity_id is None
        if verified_identity
        else grant.user_id is None
        and grant.pending_identity is not None
        and grant.pending_identity.identity_type == identity_type
        and grant.pending_identity.normalized_value == normalized_value
    )
    same_request = (
        grant.course_id == course.id
        and grant.source_type == source_type
        and grant.source_reference == source_reference
        and grant.valid_until == valid_until
        and grant.operator_id == (operator.id if operator else None)
        and grant.claim_window_seconds == claim_window_seconds
        and same_owner
    )
    if not same_request:
        raise ValueError("幂等键已被其他授权请求使用。")


@transaction.atomic
def grant_course_access(
    *,
    course,
    identity_type,
    identity_value,
    source_type,
    source_reference,
    idempotency_key,
    valid_until=None,
    operator=None,
    claim_window=timedelta(days=180),
):
    if identity_type not in PendingIdentity.Type.values:
        raise ValueError("不支持的身份类型。")
    if source_type not in CourseGrant.Source.values:
        raise ValueError("不支持的授权来源。")
    if not source_reference.strip() or not idempotency_key.strip():
        raise ValueError("来源凭证和幂等键不能为空。")
    if claim_window <= timedelta(0):
        raise ValueError("待认领有效期必须大于零。")
    claim_window_seconds = int(claim_window.total_seconds())

    normalized_value = normalize_identity_value(identity_type, identity_value)
    if identity_type == PendingIdentity.Type.EMAIL and "@" not in normalized_value:
        raise ValueError("请输入有效邮箱。")
    if identity_type == PendingIdentity.Type.PHONE and not (
        normalized_value.startswith("+86") and len(normalized_value) == 14
    ):
        raise ValueError("请输入有效的中国大陆手机号。")
    verified_identity = AccountIdentity.objects.filter(
        identity_type=identity_type,
        normalized_value=normalized_value,
        verified_at__isnull=False,
    ).select_related("user").first()
    existing = CourseGrant.objects.select_for_update().select_related("pending_identity").filter(
        idempotency_key=idempotency_key
    ).first()
    if existing:
        _ensure_idempotent_match(
            existing,
            course=course,
            normalized_value=normalized_value,
            identity_type=identity_type,
            verified_identity=verified_identity,
            source_type=source_type,
            source_reference=source_reference,
            valid_until=valid_until,
            operator=operator,
            claim_window_seconds=claim_window_seconds,
        )
        return existing, False

    try:
        with transaction.atomic():
            if verified_identity:
                grant = CourseGrant.objects.create(
                    user=verified_identity.user,
                    course=course,
                    source_type=source_type,
                    source_reference=source_reference,
                    idempotency_key=idempotency_key,
                    status=CourseGrant.Status.ACTIVE,
                    claim_window_seconds=claim_window_seconds,
                    valid_until=valid_until,
                    operator=operator,
                )
                return grant, True

            pending_identity = PendingIdentity.objects.create(
                identity_type=identity_type,
                normalized_value=normalized_value,
                expires_at=timezone.now() + claim_window,
            )
            grant = CourseGrant.objects.create(
                pending_identity=pending_identity,
                course=course,
                source_type=source_type,
                source_reference=source_reference,
                idempotency_key=idempotency_key,
                status=CourseGrant.Status.PENDING,
                claim_window_seconds=claim_window_seconds,
                valid_until=valid_until,
                operator=operator,
            )
            return grant, True
    except IntegrityError:
        existing = CourseGrant.objects.select_related("pending_identity").filter(
            idempotency_key=idempotency_key
        ).first()
        if not existing:
            raise
        _ensure_idempotent_match(
            existing,
            course=course,
            normalized_value=normalized_value,
            identity_type=identity_type,
            verified_identity=verified_identity,
            source_type=source_type,
            source_reference=source_reference,
            valid_until=valid_until,
            operator=operator,
            claim_window_seconds=claim_window_seconds,
        )
        return existing, False


@transaction.atomic
def claim_pending_grants(*, identity):
    if not identity.verified_at:
        return 0

    now = timezone.now()
    pending_identities = list(
        PendingIdentity.objects.select_for_update().filter(
            identity_type=identity.identity_type,
            normalized_value=identity.normalized_value,
            claimed_at__isnull=True,
            expires_at__gt=now,
        )
    )
    if not pending_identities:
        return 0

    grants = CourseGrant.objects.select_for_update().filter(
        pending_identity__in=pending_identities,
        status=CourseGrant.Status.PENDING,
    )
    claimed_count = grants.update(
        user=identity.user,
        pending_identity=None,
        status=CourseGrant.Status.ACTIVE,
        claimed_at=now,
    )
    PendingIdentity.objects.filter(pk__in=[item.pk for item in pending_identities]).update(
        claimed_by=identity.user,
        claimed_at=now,
    )
    return claimed_count


def user_has_course_access(*, user, course):
    return CourseGrant.objects.effective().filter(user=user, course=course).exists()


@transaction.atomic
def revoke_course_grant(*, grant_id, reason, operator=None):
    reason = reason.strip()
    if not reason:
        raise ValueError("撤销原因不能为空。")
    grant = CourseGrant.objects.select_for_update().get(pk=grant_id)
    if grant.status == CourseGrant.Status.REVOKED:
        return grant, False
    grant.status = CourseGrant.Status.REVOKED
    grant.revoked_at = timezone.now()
    grant.revoked_reason = reason
    grant.operator = operator
    grant.save(update_fields=("status", "revoked_at", "revoked_reason", "operator"))
    return grant, True


def expire_pending_grants(*, at=None):
    at = at or timezone.now()
    return CourseGrant.objects.filter(
        status=CourseGrant.Status.PENDING,
        pending_identity__expires_at__lte=at,
    ).update(status=CourseGrant.Status.EXPIRED)
