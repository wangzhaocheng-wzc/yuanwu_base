from datetime import timedelta
from uuid import uuid4

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.entitlements.models import CourseGrant

from .models import Order


class FreeCourseClaimError(ValueError):
    """A user-visible rule prevented a free course claim."""


def _free_claim_idempotency_key(*, user, course):
    return f"free-claim:{user.id}:{course.id}"


def _free_grant_idempotency_key(*, order):
    return f"free-order:{order.order_no}:course:{order.course_id}"


def _course_valid_until(*, course, now):
    if course.access_days is None:
        return None
    return now + timedelta(days=course.access_days)


@transaction.atomic
def claim_free_course(*, user, course):
    """Create the single free order and corresponding grant for a user/course."""
    if not course.is_published or not course.is_free:
        raise FreeCourseClaimError("该课程当前不能免费领取。")

    now = timezone.now()
    order = (
        Order.objects.select_for_update()
        .filter(user=user, course=course, order_type=Order.Type.FREE)
        .first()
    )
    if order is None:
        try:
            with transaction.atomic():
                order = Order.objects.create(
                    order_no=f"free-{uuid4().hex}",
                    user=user,
                    course=course,
                    order_type=Order.Type.FREE,
                    amount_fen=0,
                    status=Order.Status.PAID,
                    idempotency_key=_free_claim_idempotency_key(user=user, course=course),
                    paid_at=now,
                )
        except IntegrityError:
            order = Order.objects.select_for_update().get(
                idempotency_key=_free_claim_idempotency_key(user=user, course=course)
            )

    grant_key = _free_grant_idempotency_key(order=order)
    grant = CourseGrant.objects.select_for_update().filter(idempotency_key=grant_key).first()
    if grant is not None:
        if grant.status == CourseGrant.Status.REVOKED:
            raise FreeCourseClaimError("该免费课程权限已被撤销，请联系客服处理。")
        if grant.status == CourseGrant.Status.EXPIRED or (
            grant.valid_until is not None and grant.valid_until <= now
        ):
            raise FreeCourseClaimError("该免费课程的学习有效期已结束，请联系客服处理。")
        return order, grant, False

    grant = CourseGrant.objects.create(
        user=user,
        course=course,
        source_type=CourseGrant.Source.FREE,
        source_reference=order.order_no,
        idempotency_key=grant_key,
        status=CourseGrant.Status.ACTIVE,
        valid_until=_course_valid_until(course=course, now=now),
    )
    return order, grant, True
