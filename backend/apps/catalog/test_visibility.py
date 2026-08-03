from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant


class UnpublishedCourseVisibilityTests(APITestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title="已下架课程",
            slug="unpublished-course",
            is_published=False,
        )
        self.user = User.objects.create_user(
            email="authorized@example.com",
            username="authorized",
            password="unused-password",
        )
        CourseGrant.objects.create(
            user=self.user,
            course=self.course,
            source_type=CourseGrant.Source.ADMIN,
            source_reference="admin-grant-001",
            idempotency_key="admin-grant-001:unpublished-course",
            status=CourseGrant.Status.ACTIVE,
        )

    def test_anonymous_user_cannot_open_unpublished_course(self):
        result = self.client.get(reverse("course-detail", kwargs={"slug": self.course.slug}))
        self.assertEqual(result.status_code, status.HTTP_404_NOT_FOUND)

    def test_authorized_user_can_open_unpublished_course(self):
        self.client.force_authenticate(self.user)
        result = self.client.get(reverse("course-detail", kwargs={"slug": self.course.slug}))
        self.assertEqual(result.status_code, status.HTTP_200_OK)
