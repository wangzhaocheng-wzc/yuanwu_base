from datetime import timedelta

from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant, PendingIdentity


@override_settings(IDENTITY_VERIFICATION_ECHO_CODE=True)
class PendingGrantClaimApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="learner@example.com",
            username="learner",
            password="secure-pass-2026",
        )
        self.course = Course.objects.get(slug="workbuddy-enterprise-practice")
        pending_identity = PendingIdentity.objects.create(
            identity_type=PendingIdentity.Type.PHONE,
            normalized_value="+8613800138000",
            expires_at=timezone.now() + timedelta(days=180),
        )
        self.grant = CourseGrant.objects.create(
            course=self.course,
            pending_identity=pending_identity,
            source_type=CourseGrant.Source.LIVE_BATCH,
            source_reference="batch-2026-001",
            idempotency_key="batch-2026-001:learner:course",
            status=CourseGrant.Status.PENDING,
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
        self.grant.status = CourseGrant.Status.REVOKED
        self.grant.revoked_at = timezone.now()
        self.grant.save()
        CourseGrant.objects.create(
            user=self.user,
            course=self.course,
            source_type=CourseGrant.Source.WEBSITE,
            source_reference="order-001",
            idempotency_key="order-001:course",
            status=CourseGrant.Status.ACTIVE,
        )

        my_courses = self.client.get(reverse("learning-my-courses"))

        self.assertEqual(my_courses.status_code, status.HTTP_200_OK)
        self.assertEqual(len(my_courses.data), 1)
        self.assertEqual(my_courses.data[0]["grant_sources"], ["website"])
