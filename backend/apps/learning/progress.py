from decimal import Decimal, ROUND_HALF_UP

from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import LessonProgress


class InvalidProgressPayload(ValueError):
    pass


def _as_seconds(value, field_name):
    if isinstance(value, bool):
        raise InvalidProgressPayload(f"{field_name}必须是秒数。")
    try:
        seconds = int(float(value))
    except (TypeError, ValueError):
        raise InvalidProgressPayload(f"{field_name}必须是秒数。")
    return seconds


def normalize_ranges(*, ranges, duration_seconds):
    if not isinstance(ranges, list):
        raise InvalidProgressPayload("ranges必须是数组。")
    if len(ranges) > 20:
        raise InvalidProgressPayload("单次最多提交20个播放区间。")
    normalized = []
    for item in ranges:
        if not isinstance(item, dict):
            raise InvalidProgressPayload("播放区间格式不正确。")
        start = _as_seconds(item.get("start"), "start")
        end = _as_seconds(item.get("end"), "end")
        start = max(0, min(start, duration_seconds))
        end = max(0, min(end, duration_seconds))
        if end <= start:
            continue
        normalized.append([start, end])
    return normalized


def merge_ranges(*ranges):
    merged = []
    for start, end in sorted(ranges, key=lambda item: (item[0], item[1])):
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return merged


@transaction.atomic
def record_lesson_progress(*, user, lesson, ranges, position_seconds=None):
    duration_seconds = lesson.duration_seconds
    if duration_seconds <= 0:
        raise InvalidProgressPayload("课时视频时长尚未准备完成。")
    submitted_ranges = normalize_ranges(ranges=ranges, duration_seconds=duration_seconds)
    if position_seconds is None:
        position_seconds = max((end for _, end in submitted_ranges), default=0)
    position_seconds = max(0, min(_as_seconds(position_seconds, "position_seconds"), duration_seconds))
    try:
        progress = LessonProgress.objects.select_for_update().get(user=user, lesson=lesson)
    except LessonProgress.DoesNotExist:
        try:
            with transaction.atomic():
                progress = LessonProgress.objects.create(user=user, lesson=lesson)
        except IntegrityError:
            progress = LessonProgress.objects.select_for_update().get(user=user, lesson=lesson)
    merged_ranges = merge_ranges(*(progress.watched_ranges or []), *submitted_ranges)
    watched_seconds = sum(end - start for start, end in merged_ranges)
    completion_ratio = (Decimal(watched_seconds) / Decimal(duration_seconds) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    progress.watched_ranges = merged_ranges
    progress.watched_seconds = watched_seconds
    progress.last_position_seconds = position_seconds
    progress.completion_ratio = completion_ratio
    if completion_ratio >= Decimal("90.00") and progress.completed_at is None:
        progress.completed_at = timezone.now()
    progress.save(
        update_fields=(
            "watched_ranges",
            "watched_seconds",
            "last_position_seconds",
            "completion_ratio",
            "completed_at",
            "updated_at",
        )
    )
    return progress
