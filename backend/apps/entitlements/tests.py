from datetime import timedelta

from django.test import override_settings
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant, PendingIdentity
from apps.entitlements.services import grant_course_access, revoke_course_grant


@override_settings(IDENTITY_VERIFICATION_ECHO_CODE=True)
class PendingGrantClaimApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="learner@example.com",
            username="learner",
            password="secure-pass-2026",
        )
        self.course = Course.objects.create(
            title="WorkBuddy 企业实战课程",
            slug="workbuddy-enterprise-practice",
            price_fen=23900,
            is_published=True,
        )
        self.grant, _ = grant_course_access(
            course=self.course,
            identity_type=PendingIdentity.Type.PHONE,
            identity_value="13800138000",
            source_type=CourseGrant.Source.LIVE_BATCH,
            source_reference="batch-2026-001",
            idempotency_key="batch-2026-001:learner:course",
        )
        self.client.force_authenticate(self.user)

    def test_verified_phone_claims_pending_grant_and_lists_course(self):
        challenge = self.client.post(
            reverse("auth-identity-challenge"),
            {"type": "phone", "value": "138 0013 8000"},
            format="json",
        )

        self.assertEqual(challenge.status_code, status.HTTP_201_CREATED)
        self.assertIn("debug_code", challenge.data)

        verification = self.client.post(
            reverse("auth-identity-verify"),
            {
                "challenge_id": challenge.data["challenge_id"],
                "code": challenge.data["debug_code"],
            },
            format="json",
        )

        self.assertEqual(verification.status_code, status.HTTP_200_OK)
        self.assertEqual(verification.data["claimed_grants"], 1)

        self.grant.refresh_from_db()
        self.assertEqual(self.grant.user, self.user)
        self.assertEqual(self.grant.status, CourseGrant.Status.ACTIVE)
        self.assertIsNotNone(self.grant.claimed_at)

        my_courses = self.client.get(reverse("learning-my-courses"))

        self.assertEqual(my_courses.status_code, status.HTTP_200_OK)
        self.assertEqual(len(my_courses.data), 1)
        self.assertEqual(my_courses.data[0]["slug"], self.course.slug)
        self.assertEqual(my_courses.data[0]["grant_sources"], ["live_batch"])

    def test_revoking_one_source_keeps_course_visible_when_another_is_active(self):
        self.grant.user = self.user
        self.grant.pending_identity = None
        self.grant.status = CourseGrant.Status.ACTIVE
        self.grant.save()
        CourseGrant.objects.create(
            user=self.user,
            course=self.course,
            source_type=CourseGrant.Source.WEBSITE,
            source_reference="order-001",
            idempotency_key="order-001:course",
            status=CourseGrant.Status.ACTIVE,
        )
        revoke_course_grant(grant_id=self.grant.id, reason="撤销直播批次授权")

        my_courses = self.client.get(reverse("learning-my-courses"))

        self.assertEqual(my_courses.status_code, status.HTTP_200_OK)
        self.assertEqual(len(my_courses.data), 1)
        self.assertEqual(my_courses.data[0]["grant_sources"], ["website"])

    def test_pending_grant_creation_is_idempotent_and_expires_after_claim_window(self):
        duplicate, created = grant_course_access(
            course=self.course,
            identity_type=PendingIdentity.Type.PHONE,
            identity_value="13800138000",
            source_type=CourseGrant.Source.LIVE_BATCH,
            source_reference="batch-2026-001",
            idempotency_key="batch-2026-001:learner:course",
        )
        self.assertFalse(created)
        self.assertEqual(duplicate.id, self.grant.id)

        with self.assertRaisesMessage(ValueError, "幂等键已被其他授权请求使用"):
            grant_course_access(
                course=self.course,
                identity_type=PendingIdentity.Type.PHONE,
                identity_value="13800138000",
                source_type=CourseGrant.Source.LIVE_BATCH,
                source_reference="different-batch",
                idempotency_key="batch-2026-001:learner:course",
            )
        with self.assertRaisesMessage(ValueError, "幂等键已被其他授权请求使用"):
            grant_course_access(
                course=self.course,
                identity_type=PendingIdentity.Type.PHONE,
                identity_value="13800138000",
                source_type=CourseGrant.Source.LIVE_BATCH,
                source_reference="batch-2026-001",
                idempotency_key="batch-2026-001:learner:course",
                claim_window=timedelta(days=30),
            )

        self.grant.pending_identity.expires_at = timezone.now() - timedelta(seconds=1)
        self.grant.pending_identity.save(update_fields=("expires_at",))
        call_command("expire_pending_grants")
        self.grant.refresh_from_db()
        self.assertEqual(self.grant.status, CourseGrant.Status.EXPIRED)

    def test_permanent_grant_takes_priority_over_limited_grant(self):
        self.grant.user = self.user
        self.grant.pending_identity = None
        self.grant.status = CourseGrant.Status.ACTIVE
        self.grant.valid_until = None
        self.grant.save()
        CourseGrant.objects.create(
            user=self.user,
            course=self.course,
            source_type=CourseGrant.Source.WEBSITE,
            source_reference="limited-order",
            idempotency_key="limited-order:course",
            status=CourseGrant.Status.ACTIVE,
            valid_until=timezone.now() + timedelta(days=30),
        )

        my_courses = self.client.get(reverse("learning-my-courses"))

        self.assertEqual(my_courses.status_code, status.HTTP_200_OK)
        self.assertIsNone(my_courses.data[0]["valid_until"])
