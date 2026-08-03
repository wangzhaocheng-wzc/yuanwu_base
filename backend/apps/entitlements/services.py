from django.db import transaction
from django.utils import timezone

from .models import CourseGrant, PendingIdentity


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

