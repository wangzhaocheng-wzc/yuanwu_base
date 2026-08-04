from django.conf import settings
from django.db import models
from apps.catalog.models import Lesson


class LessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="lesson_progress", on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, related_name="progress_records", on_delete=models.CASCADE)
    watched_seconds = models.PositiveIntegerField(default=0)
    last_position_seconds = models.PositiveIntegerField(default=0)
    watched_ranges = models.JSONField(default=list)
    completion_ratio = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "lesson"), name="unique_user_lesson_progress")]


class VideoAsset(models.Model):
    class TranscodeStatus(models.TextChoices):
        PENDING = "pending", "待处理"
        PROCESSING = "processing", "转码中"
        READY = "ready", "可播放"
        FAILED = "failed", "处理失败"

    lesson = models.OneToOneField(Lesson, related_name="video_asset", on_delete=models.CASCADE)
    provider = models.CharField(max_length=32)
    provider_media_id = models.CharField(max_length=255)
    transcode_status = models.CharField(max_length=16, choices=TranscodeStatus.choices, default=TranscodeStatus.PENDING)
    duration_seconds = models.PositiveIntegerField(default=0)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("provider", "provider_media_id"),
                name="unique_video_provider_media",
            )
        ]


class SubtitleTrack(models.Model):
    class Format(models.TextChoices):
        SRT = "srt", "SRT"
        VTT = "vtt", "VTT"

    class Status(models.TextChoices):
        PENDING = "pending", "待处理"
        READY = "ready", "可用"
        FAILED = "failed", "处理失败"

    lesson = models.ForeignKey(Lesson, related_name="subtitle_tracks", on_delete=models.CASCADE)
    language = models.CharField(max_length=16)
    format = models.CharField(max_length=8, choices=Format.choices)
    asset_ref = models.CharField(max_length=255)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("lesson", "language", "format"),
                name="unique_lesson_subtitle_track",
            )
        ]


class PracticePlan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="practice_plans", on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, related_name="practice_plans", on_delete=models.CASCADE)
    goal = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "lesson"), name="unique_user_lesson_practice_plan")]


class PracticeItem(models.Model):
    practice_plan = models.ForeignKey(PracticePlan, related_name="items", on_delete=models.CASCADE)
    content = models.CharField(max_length=280)
    sort_order = models.PositiveIntegerField()
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("sort_order",)
        constraints = [
            models.UniqueConstraint(
                fields=("practice_plan", "sort_order"),
                name="unique_practice_item_order",
            )
        ]
