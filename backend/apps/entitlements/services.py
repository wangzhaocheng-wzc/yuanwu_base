from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import AccountIdentity, normalize_identity_value

from .models import CourseGrant, PendingIdentity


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
    existing = CourseGrant.objects.select_for_update().filter(idempotency_key=idempotency_key).first()
    if existing:
        return existing, False

    normalized_value = normalize_identity_value(identity_type, identity_value)
    verified_identity = AccountIdentity.objects.filter(
        identity_type=identity_type,
        normalized_value=normalized_value,
        verified_at__isnull=False,
    ).select_related("user").first()

    if verified_identity:
        grant = CourseGrant.objects.create(
            user=verified_identity.user,
            course=course,
            source_type=source_type,
            source_reference=source_reference,
            idempotency_key=idempotency_key,
            status=CourseGrant.Status.ACTIVE,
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
        valid_until=valid_until,
        operator=operator,
    )
    return grant, True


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
