from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.catalog.models import Course, Lesson
from apps.entitlements.models import CourseGrant
from apps.learning.models import SubtitleTrack, VideoAsset


class FakePlaybackProvider:
    def issue(self, *, asset, user=None):
        return {
            "stream_url": f"https://video.example.test/{asset.provider_media_id}/signed.m3u8",
            "expires_at": timezone.now() + timedelta(minutes=5),
            "subtitle_urls": {"zh-CN:vtt": "https://video.example.test/preview-001/subtitle.vtt"},
        }


class PlaybackAccessApiTests(APITestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title="视频播放测试课程",
            slug="video-playback-test",
            is_published=True,
        )
        self.preview_lesson = Lesson.objects.create(
            course=self.course,
            title="公开试看",
            order=1,
            duration_seconds=1200,
            is_preview=True,
            is_published=True,
        )

    def test_public_preview_reaches_the_video_availability_check_without_login(self):
        response = self.client.get(reverse("learning-lesson-playback", args=[self.preview_lesson.id]))

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data["code"], "VIDEO_NOT_READY")

    def test_formal_lesson_requires_an_authenticated_active_enrollment(self):
        formal_lesson = Lesson.objects.create(
            course=self.course,
            title="仅限学员观看",
            order=2,
            duration_seconds=1200,
            is_preview=False,
            is_published=True,
        )

        response = self.client.get(reverse("learning-lesson-playback", args=[formal_lesson.id]))

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["code"], "NO_ACTIVE_ENROLLMENT")

    @override_settings(LEARNING_PLAYBACK_PROVIDER="apps.learning.tests.FakePlaybackProvider")
    def test_public_preview_with_a_ready_asset_receives_short_lived_playback_information(self):
        VideoAsset.objects.create(
            lesson=self.preview_lesson,
            provider="test",
            provider_media_id="preview-001",
            transcode_status=VideoAsset.TranscodeStatus.READY,
            duration_seconds=1200,
        )

        response = self.client.get(reverse("learning-lesson-playback", args=[self.preview_lesson.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["access"], "preview")
        self.assertEqual(response.data["stream"]["format"], "hls")
        self.assertEqual(response.data["stream"]["url"], "https://video.example.test/preview-001/signed.m3u8")
        self.assertIsNone(response.data["watermark"])

    @override_settings(LEARNING_PLAYBACK_PROVIDER="apps.learning.tests.FakePlaybackProvider")
    def test_ready_subtitle_track_is_returned_only_with_a_provider_issued_url(self):
        VideoAsset.objects.create(
            lesson=self.preview_lesson,
            provider="test",
            provider_media_id="preview-001",
            transcode_status=VideoAsset.TranscodeStatus.READY,
            duration_seconds=1200,
        )
        SubtitleTrack.objects.create(
            lesson=self.preview_lesson,
            language="zh-CN",
            format=SubtitleTrack.Format.VTT,
            asset_ref="subtitle-provider-key",
            status=SubtitleTrack.Status.READY,
        )

        response = self.client.get(reverse("learning-lesson-playback", args=[self.preview_lesson.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["subtitles"], [{
            "language": "zh-CN",
            "format": "vtt",
            "url": "https://video.example.test/preview-001/subtitle.vtt",
        }])


class ProgressIntervalApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="progress@example.com",
            username="progress-user",
            password="secure-pass-2026",
        )
        self.course = Course.objects.create(title="进度测试课程", slug="progress-test", is_published=True)
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="正式课时",
            order=1,
            duration_seconds=100,
            is_published=True,
        )
        CourseGrant.objects.create(
            user=self.user,
            course=self.course,
            source_type=CourseGrant.Source.ADMIN,
            source_reference="progress-test",
            idempotency_key="progress-test:grant",
            status=CourseGrant.Status.ACTIVE,
        )
        self.client.force_authenticate(self.user)

    def test_overlapping_playback_ranges_count_only_unique_coverage_and_complete_at_ninety_percent(self):
        first = self.client.put(
            reverse("learning-lesson-progress", args=[self.lesson.id]),
            {"ranges": [{"start": 0, "end": 60}], "position_seconds": 60},
            format="json",
        )
        second = self.client.put(
            reverse("learning-lesson-progress", args=[self.lesson.id]),
            {"ranges": [{"start": 40, "end": 100}], "position_seconds": 100},
            format="json",
        )

        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(first.data["watched_seconds"], 60)
        self.assertFalse(first.data["completed"])
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.assertEqual(second.data["watched_seconds"], 100)
        self.assertEqual(second.data["last_position_seconds"], 100)
        self.assertTrue(second.data["completed"])

    def test_authorized_learner_can_save_a_private_practice_goal_and_checklist(self):
        saved = self.client.put(
            reverse("learning-lesson-practice", args=[self.lesson.id]),
            {
                "goal": "用自己的经营数据完成一次汇报。",
                "items": [
                    {"content": "准备数据", "completed": True},
                    {"content": "复核结论", "completed": False},
                ],
            },
            format="json",
        )
        loaded = self.client.get(reverse("learning-lesson-practice", args=[self.lesson.id]))

        self.assertEqual(saved.status_code, status.HTTP_200_OK)
        self.assertEqual(saved.data["goal"], "用自己的经营数据完成一次汇报。")
        self.assertEqual([item["content"] for item in saved.data["items"]], ["准备数据", "复核结论"])
        self.assertTrue(saved.data["items"][0]["completed"])
        self.assertEqual(loaded.data["goal"], saved.data["goal"])
        self.assertEqual(len(loaded.data["items"]), 2)

    def test_authorized_learner_can_load_their_course_lesson_list_with_progress(self):
        self.client.put(
            reverse("learning-lesson-progress", args=[self.lesson.id]),
            {"ranges": [{"start": 0, "end": 25}], "position_seconds": 25},
            format="json",
        )

        response = self.client.get(reverse("learning-course-detail", args=[self.course.slug]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["slug"], self.course.slug)
        self.assertEqual(response.data["lessons"][0]["id"], self.lesson.id)
        self.assertEqual(response.data["lessons"][0]["progress"]["watched_seconds"], 25)
        self.assertFalse(response.data["lessons"][0]["progress"]["completed"])

    @override_settings(LEARNING_PLAYBACK_PROVIDER="apps.learning.tests.FakePlaybackProvider")
    def test_formal_playback_returns_resume_position_and_a_masked_watermark(self):
        VideoAsset.objects.create(
            lesson=self.lesson,
            provider="test",
            provider_media_id="preview-001",
            transcode_status=VideoAsset.TranscodeStatus.READY,
            duration_seconds=100,
        )
        self.client.put(
            reverse("learning-lesson-progress", args=[self.lesson.id]),
            {"ranges": [{"start": 0, "end": 25}], "position_seconds": 25},
            format="json",
        )

        response = self.client.get(reverse("learning-lesson-playback", args=[self.lesson.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["access"], "granted")
        self.assertEqual(response.data["progress"]["last_position_seconds"], 25)
        self.assertEqual(response.data["watermark"]["label"], "学员 · p***@example.com")
