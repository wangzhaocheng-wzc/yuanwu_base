from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import AccountIdentity, User
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant
from apps.entitlements.services import revoke_course_grant


class WorkBuddySeedTests(TestCase):
    def test_seed_command_is_idempotent_and_creates_expected_course(self):
        call_command("seed_workbuddy_course")
        call_command("seed_workbuddy_course")

        course = Course.objects.get(slug="workbuddy-enterprise-practice")
        self.assertEqual(course.title, "WorkBuddy 企业实战课程")
        self.assertEqual(course.price_fen, 23900)
        self.assertEqual(course.estimated_duration_minutes, 1200)
        self.assertEqual(course.lessons.count(), 8)
        self.assertEqual(course.lessons.first().duration_seconds, 1200)
        self.assertTrue(course.lessons.first().is_preview)
        self.assertEqual(
            course.lessons.get(order=7).title,
            "Codex工具基础入门与桌面宠物实战",
        )


class FreeCourseClaimApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="free-learner@example.com",
            username="free-learner",
            password="secure-pass-2026",
        )
        AccountIdentity.objects.create(
            user=self.user,
            identity_type=AccountIdentity.Type.EMAIL,
            normalized_value=self.user.email,
            verified_at="2026-08-04T00:00:00Z",
            is_primary=True,
        )
        self.course = Course.objects.create(
            title="免费 AI 体验课程",
            slug="free-ai-practice",
            summary="用于验证免费领取流程。",
            is_free=True,
            is_published=True,
            access_days=30,
        )
        self.client.force_authenticate(self.user)

    def test_verified_user_can_claim_a_published_free_course(self):
        response = self.client.post(
            reverse("course-free-claim", args=[self.course.slug]),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["course"]["slug"], self.course.slug)
        self.assertEqual(response.data["grant_source"], "free")
        self.assertEqual(response.data["order"]["amount_fen"], 0)
        self.assertEqual(response.data["order"]["status"], "paid")
        self.assertFalse(response.data["already_claimed"])

    def test_repeating_a_free_claim_returns_the_existing_order_and_course_access(self):
        first = self.client.post(
            reverse("course-free-claim", args=[self.course.slug]),
            format="json",
        )
        second = self.client.post(
            reverse("course-free-claim", args=[self.course.slug]),
            format="json",
        )
        my_courses = self.client.get(reverse("learning-my-courses"))

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.assertTrue(second.data["already_claimed"])
        self.assertEqual(second.data["order"]["order_no"], first.data["order"]["order_no"])
        self.assertEqual([course["slug"] for course in my_courses.data], [self.course.slug])

    def test_revoked_free_claim_returns_a_customer_service_message_without_reopening_access(self):
        self.client.post(reverse("course-free-claim", args=[self.course.slug]), format="json")
        grant = CourseGrant.objects.get(user=self.user, course=self.course, source_type=CourseGrant.Source.FREE)
        revoke_course_grant(grant_id=grant.id, reason="运营撤销")

        response = self.client.post(
            reverse("course-free-claim", args=[self.course.slug]),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data["code"], "FREE_CLAIM_UNAVAILABLE")
        self.assertIn("请联系客服", response.data["detail"])
