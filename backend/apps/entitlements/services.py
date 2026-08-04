from datetime import timedelta

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from apps.accounts.models import AccountIdentity, normalize_identity_value

from .models import CourseGrant, PendingIdentity


class ManualGrantValidationError(ValueError):
    """An input or state error that an operations user can safely see."""


class ManualGrantConfirmationRequired(ManualGrantValidationError):
    def __init__(self, existing_access):
        super().__init__("所选课程已有其他有效授权，请确认后继续。")
        self.existing_access = existing_access


class EffectiveManualGrantExists(ManualGrantValidationError):
    def __init__(self, course_titles):
        super().__init__(f"以下课程已有有效的管理员授权，请先撤销后重新授权：{'、'.join(course_titles)}。")
        self.course_titles = course_titles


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


def _validated_manual_identity(*, identity_type, identity_value):
    if identity_type not in PendingIdentity.Type.values:
        raise ManualGrantValidationError("不支持的身份类型。")
    normalized_value = normalize_identity_value(identity_type, identity_value)
    if identity_type == PendingIdentity.Type.EMAIL and "@" not in normalized_value:
        raise ManualGrantValidationError("请输入有效邮箱。")
    if identity_type == PendingIdentity.Type.PHONE and not (
        normalized_value.startswith("+86") and len(normalized_value) == 14
    ):
        raise ManualGrantValidationError("请输入有效的中国大陆手机号。")
    return normalized_value


def _manual_source_reference(*, operator, operation_id):
    if not isinstance(operation_id, str):
        raise ManualGrantValidationError("操作编号格式不正确。")
    operation_id = (operation_id or "").strip()
    if not operation_id or len(operation_id) > 80:
        raise ManualGrantValidationError("操作编号不能为空且不能超过80个字符。")
    return f"manual:{operator.id}:{operation_id}"


def _manual_idempotency_key(*, operation_id, course_id):
    return f"manual:{operation_id}:course:{course_id}"


def _verified_identity_for_manual_grant(*, identity_type, normalized_value, lock=False):
    identities = AccountIdentity.objects.filter(
        identity_type=identity_type,
        normalized_value=normalized_value,
        verified_at__isnull=False,
    ).select_related("user")
    if lock:
        identities = identities.select_for_update()
    return identities.first()


def _manual_grant_owner_filter(*, identity_type, normalized_value, verified_identity, now):
    if verified_identity:
        return Q(user_id=verified_identity.user_id)
    return (
        Q(
            pending_identity__identity_type=identity_type,
            pending_identity__normalized_value=normalized_value,
            pending_identity__claimed_at__isnull=True,
            pending_identity__expires_at__gt=now,
        )
        & Q(status=CourseGrant.Status.PENDING)
        & (Q(valid_until__isnull=True) | Q(valid_until__gt=now))
    )


def manual_existing_effective_access(*, identity_type, identity_value, courses):
    """Return non-admin access that requires a deliberate operations acknowledgement."""
    normalized_value = _validated_manual_identity(
        identity_type=identity_type,
        identity_value=identity_value,
    )
    verified_identity = _verified_identity_for_manual_grant(
        identity_type=identity_type,
        normalized_value=normalized_value,
    )
    if not verified_identity:
        return []

    now = timezone.now()
    grants = CourseGrant.objects.effective(at=now).filter(
        user_id=verified_identity.user_id,
        course__in=courses,
    ).exclude(source_type=CourseGrant.Source.ADMIN).values_list("course_id", "source_type")
    sources_by_course = {}
    for course_id, source_type in grants:
        sources_by_course.setdefault(course_id, set()).add(source_type)
    return [
        {
            "course": {"id": course.id, "title": course.title},
            "source_types": sorted(sources_by_course.get(course.id, set())),
        }
        for course in courses
        if course.id in sources_by_course
    ]


@transaction.atomic
def grant_manual_course_access(
    *,
    courses,
    identity_type,
    identity_value,
    operation_id,
    operator,
    valid_until=None,
    confirm_existing_access=False,
):
    """Create a source-specific administrator grant for each selected course.

    The operation identifier is stable across a browser's acknowledgement step,
    so a repeated submission returns the original grant instead of duplicating it.
    """
    if not courses:
        raise ManualGrantValidationError("请至少选择一门已发布课程。")
    if not operator or not operator.is_superuser:
        raise ManualGrantValidationError("仅超级管理员可以创建单个授权。")

    normalized_value = _validated_manual_identity(
        identity_type=identity_type,
        identity_value=identity_value,
    )
    source_reference = _manual_source_reference(operator=operator, operation_id=operation_id)
    now = timezone.now()
    verified_identity = _verified_identity_for_manual_grant(
        identity_type=identity_type,
        normalized_value=normalized_value,
        lock=True,
    )
    operation_grants = list(
        CourseGrant.objects.select_for_update().filter(
            source_type=CourseGrant.Source.ADMIN,
            source_reference=source_reference,
        )
    )
    selected_course_ids = {course.id for course in courses}
    if operation_grants:
        if {grant.course_id for grant in operation_grants} != selected_course_ids:
            raise ManualGrantValidationError("操作编号已被其他授权请求使用。")
        grants = []
        for course in courses:
            grant, _ = grant_course_access(
                course=course,
                identity_type=identity_type,
                identity_value=normalized_value,
                source_type=CourseGrant.Source.ADMIN,
                source_reference=source_reference,
                idempotency_key=_manual_idempotency_key(operation_id=operation_id, course_id=course.id),
                valid_until=valid_until,
                operator=operator,
            )
            grants.append(grant)
        return grants, {"granted": 0, "pending_claim": 0}

    owner_filter = _manual_grant_owner_filter(
        identity_type=identity_type,
        normalized_value=normalized_value,
        verified_identity=verified_identity,
        now=now,
    )
    existing_manual_courses = CourseGrant.objects.select_for_update().filter(
        owner_filter,
        course__in=courses,
        source_type=CourseGrant.Source.ADMIN,
    )
    if verified_identity:
        existing_manual_courses = existing_manual_courses.filter(
            status=CourseGrant.Status.ACTIVE,
            valid_from__lte=now,
        ).filter(Q(valid_until__isnull=True) | Q(valid_until__gt=now))
    existing_manual_titles = list(
        existing_manual_courses.select_related("course").values_list("course__title", flat=True)
    )
    if existing_manual_titles:
        raise EffectiveManualGrantExists(existing_manual_titles)

    existing_access = manual_existing_effective_access(
        identity_type=identity_type,
        identity_value=normalized_value,
        courses=courses,
    )
    if existing_access and not confirm_existing_access:
        raise ManualGrantConfirmationRequired(existing_access)

    grants = []
    result = {"granted": 0, "pending_claim": 0}
    for course in courses:
        grant, created = grant_course_access(
            course=course,
            identity_type=identity_type,
            identity_value=normalized_value,
            source_type=CourseGrant.Source.ADMIN,
            source_reference=source_reference,
            idempotency_key=_manual_idempotency_key(operation_id=operation_id, course_id=course.id),
            valid_until=valid_until,
            operator=operator,
        )
        grants.append(grant)
        if created:
            result["granted" if grant.status == CourseGrant.Status.ACTIVE else "pending_claim"] += 1
    return grants, result


@transaction.atomic
def revoke_manual_course_grant(*, grant_id, reason, operator):
    if not operator or not operator.is_superuser:
        raise ManualGrantValidationError("仅超级管理员可以撤销单个授权。")
    grant = CourseGrant.objects.select_for_update().get(pk=grant_id)
    if grant.source_type != CourseGrant.Source.ADMIN:
        raise ManualGrantValidationError("只能撤销管理员来源的单个授权。")
    return revoke_course_grant(grant_id=grant.id, reason=reason, operator=operator)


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
