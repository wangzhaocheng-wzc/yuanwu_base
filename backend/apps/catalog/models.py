from django.conf import settings
from django.db import models


class Course(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    summary = models.TextField(blank=True)
    price_fen = models.PositiveIntegerField(default=0)
    is_free = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    access_days = models.PositiveIntegerField(null=True, blank=True)
    estimated_duration_minutes = models.PositiveIntegerField(default=0)
    seed_key = models.CharField(max_length=64, unique=True, null=True, blank=True)

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(Course, related_name="lessons", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField()
    duration_seconds = models.PositiveIntegerField(default=0)
    is_preview = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    video_provider_id = models.CharField(max_length=255, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("course", "order"), name="unique_lesson_order")]
        ordering = ("order",)


class Enrollment(models.Model):
    class Source(models.TextChoices):
        WEBSITE = "website", "网站购买"
        FREE = "free", "免费领取"
        LIVE_BATCH = "live_batch", "直播批量开通"
        ADMIN = "admin", "管理员开通"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="enrollments", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="enrollments", on_delete=models.CASCADE)
    source = models.CharField(max_length=32, choices=Source.choices)
    valid_until = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    batch_key = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=("user", "course", "revoked_at"))]

    @property
    def active(self):
        from django.utils import timezone
        return not self.revoked_at and (not self.valid_until or self.valid_until > timezone.now())
