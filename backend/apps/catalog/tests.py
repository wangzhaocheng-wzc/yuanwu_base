from django.core.management import call_command
from django.test import TestCase

from apps.catalog.models import Course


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

