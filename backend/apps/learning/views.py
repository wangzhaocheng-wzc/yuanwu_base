from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, response, views
from apps.catalog.models import Course, Lesson
from apps.entitlements.models import CourseGrant
from apps.entitlements.services import user_has_course_access
from .models import LessonProgress, PracticeItem, PracticePlan, SubtitleTrack, VideoAsset
from .playback import PlaybackUnavailable, issue_playback
from .progress import InvalidProgressPayload, record_lesson_progress


class MyCoursesView(views.APIView):
    def get(self, request):
        grants = CourseGrant.objects.effective().filter(user=request.user).select_related("course").order_by("course_id", "source_type")
        courses = {}
        for grant in grants:
            item = courses.setdefault(
                grant.course_id,
                {
                    "id": grant.course_id,
                    "title": grant.course.title,
                    "slug": grant.course.slug,
                    "summary": grant.course.summary,
                    "estimated_duration_minutes": grant.course.estimated_duration_minutes,
                    "grant_sources": [],
                    "valid_until": None,
                    "has_permanent_grant": False,
                },
            )
            if grant.source_type not in item["grant_sources"]:
                item["grant_sources"].append(grant.source_type)
            if grant.valid_until is None:
                item["has_permanent_grant"] = True
                item["valid_until"] = None
            elif not item["has_permanent_grant"] and (
                item["valid_until"] is None or grant.valid_until > item["valid_until"]
            ):
                item["valid_until"] = grant.valid_until
        result = []
        for item in courses.values():
            item.pop("has_permanent_grant")
            result.append(item)
        return response.Response(result)


class LearningCourseDetailView(views.APIView):
    def get(self, request, slug):
        course = get_object_or_404(Course, slug=slug, is_published=True)
        if not user_has_course_access(user=request.user, course=course):
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        lessons = list(
            course.lessons.filter(is_published=True).select_related("video_asset").order_by("order")
        )
        progress_by_lesson_id = {
            progress.lesson_id: progress
            for progress in LessonProgress.objects.filter(user=request.user, lesson__in=lessons)
        }
        return response.Response(
            {
                "id": course.id,
                "title": course.title,
                "slug": course.slug,
                "summary": course.summary,
                "lessons": [
                    {
                        "id": lesson.id,
                        "title": lesson.title,
                        "order": lesson.order,
                        "duration_seconds": (
                            lesson.video_asset.duration_seconds
                            if hasattr(lesson, "video_asset") and lesson.video_asset.duration_seconds
                            else lesson.duration_seconds
                        ),
                        "is_preview": lesson.is_preview,
                        "video_status": (
                            lesson.video_asset.transcode_status
                            if hasattr(lesson, "video_asset")
                            else VideoAsset.TranscodeStatus.PENDING
                        ),
                        "progress": {
                            "watched_seconds": progress_by_lesson_id.get(lesson.id).watched_seconds if lesson.id in progress_by_lesson_id else 0,
                            "last_position_seconds": progress_by_lesson_id.get(lesson.id).last_position_seconds if lesson.id in progress_by_lesson_id else 0,
                            "completion_ratio": float(progress_by_lesson_id.get(lesson.id).completion_ratio) if lesson.id in progress_by_lesson_id else 0,
                            "completed": bool(progress_by_lesson_id.get(lesson.id).completed_at) if lesson.id in progress_by_lesson_id else False,
                        },
                    }
                    for lesson in lessons
                ],
            }
        )


class ProgressView(views.APIView):
    def put(self, request, lesson_id):
        lesson = Lesson.objects.select_related("course").get(pk=lesson_id)
        if not lesson.is_published:
            return response.Response({"code": "LESSON_NOT_PUBLISHED"}, status=404)
        if not user_has_course_access(user=request.user, course=lesson.course) and not lesson.is_preview:
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        ranges = request.data.get("ranges")
        if ranges is None:
            watched_seconds = request.data.get("watched_seconds", 0)
            ranges = [{"start": 0, "end": watched_seconds}]
        try:
            progress = record_lesson_progress(
                user=request.user,
                lesson=lesson,
                ranges=ranges,
                position_seconds=request.data.get("position_seconds"),
            )
        except InvalidProgressPayload as error:
            return response.Response({"code": "INVALID_PROGRESS", "detail": str(error)}, status=400)
        return response.Response(
            {
                "lesson_id": lesson.id,
                "watched_seconds": progress.watched_seconds,
                "last_position_seconds": progress.last_position_seconds,
                "completion_ratio": progress.completion_ratio,
                "completed": bool(progress.completed_at),
            }
        )


class LessonPlaybackView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, lesson_id):
        lesson = get_object_or_404(Lesson.objects.select_related("course"), pk=lesson_id, is_published=True)
        if not lesson.is_preview and (
            not request.user.is_authenticated
            or not user_has_course_access(user=request.user, course=lesson.course)
        ):
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        try:
            asset = lesson.video_asset
        except VideoAsset.DoesNotExist:
            return response.Response(
                {"code": "VIDEO_NOT_READY", "detail": "视频正在准备中，请稍后再试。"},
                status=409,
            )
        if asset.transcode_status != VideoAsset.TranscodeStatus.READY:
            return response.Response(
                {"code": "VIDEO_NOT_READY", "detail": "视频正在准备中，请稍后再试。"},
                status=409,
            )
        try:
            playback = issue_playback(asset=asset, user=request.user if request.user.is_authenticated else None)
        except PlaybackUnavailable:
            return response.Response(
                {"code": "VIDEO_NOT_READY", "detail": "视频正在准备中，请稍后再试。"},
                status=409,
            )
        watermark = None
        progress_payload = None
        if not lesson.is_preview:
            display_name = request.user.display_name or "学员"
            email_name, _, email_domain = request.user.email.partition("@")
            masked_email = f"{email_name[:1]}***@{email_domain}" if email_domain else ""
            watermark = {"label": " · ".join(item for item in (display_name, masked_email) if item)}
            progress = LessonProgress.objects.filter(user=request.user, lesson=lesson).first()
            progress_payload = {
                "watched_seconds": progress.watched_seconds if progress else 0,
                "last_position_seconds": progress.last_position_seconds if progress else 0,
                "completion_ratio": float(progress.completion_ratio) if progress else 0,
                "completed": bool(progress and progress.completed_at),
            }
        subtitle_urls = playback.get("subtitle_urls", {})
        subtitles = []
        for track in lesson.subtitle_tracks.filter(status=SubtitleTrack.Status.READY).order_by("language", "format"):
            url = subtitle_urls.get(f"{track.language}:{track.format}")
            if url:
                subtitles.append({"language": track.language, "format": track.format, "url": url})
        return response.Response(
            {
                "lesson": {"id": lesson.id, "title": lesson.title, "duration_seconds": asset.duration_seconds or lesson.duration_seconds},
                "access": "preview" if lesson.is_preview else "granted",
                "stream": {"format": "hls", "url": playback["stream_url"], "expires_at": playback["expires_at"]},
                "watermark": watermark,
                "progress": progress_payload,
                "subtitles": subtitles,
            }
        )


def _practice_payload(plan):
    if plan is None:
        return {"goal": "", "items": []}
    return {
        "goal": plan.goal,
        "items": [
            {"id": item.id, "content": item.content, "completed": bool(item.completed_at)}
            for item in plan.items.all()
        ],
    }


class LessonPracticeView(views.APIView):
    def _lesson_with_access(self, request, lesson_id):
        lesson = get_object_or_404(Lesson.objects.select_related("course"), pk=lesson_id, is_published=True)
        if not user_has_course_access(user=request.user, course=lesson.course):
            return None
        return lesson

    def get(self, request, lesson_id):
        lesson = self._lesson_with_access(request, lesson_id)
        if lesson is None:
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        plan = PracticePlan.objects.filter(user=request.user, lesson=lesson).prefetch_related("items").first()
        return response.Response(_practice_payload(plan))

    def put(self, request, lesson_id):
        lesson = self._lesson_with_access(request, lesson_id)
        if lesson is None:
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        goal = str(request.data.get("goal", "")).strip()
        items = request.data.get("items", [])
        if len(goal) > 200:
            return response.Response({"code": "INVALID_PRACTICE", "detail": "实践目标不能超过200个字符。"}, status=400)
        if not isinstance(items, list) or len(items) > 20:
            return response.Response({"code": "INVALID_PRACTICE", "detail": "待办清单最多20项。"}, status=400)
        normalized_items = []
        for item in items:
            if not isinstance(item, dict):
                return response.Response({"code": "INVALID_PRACTICE", "detail": "待办项格式不正确。"}, status=400)
            content = str(item.get("content", "")).strip()
            if not content or len(content) > 280:
                return response.Response({"code": "INVALID_PRACTICE", "detail": "待办项不能为空且不能超过280个字符。"}, status=400)
            normalized_items.append({"content": content, "completed": bool(item.get("completed"))})
        with transaction.atomic():
            plan, _ = PracticePlan.objects.select_for_update().get_or_create(
                user=request.user,
                lesson=lesson,
            )
            plan.goal = goal
            plan.save(update_fields=("goal", "updated_at"))
            plan.items.all().delete()
            now = timezone.now()
            PracticeItem.objects.bulk_create(
                [
                    PracticeItem(
                        practice_plan=plan,
                        content=item["content"],
                        sort_order=index,
                        completed_at=now if item["completed"] else None,
                    )
                    for index, item in enumerate(normalized_items, start=1)
                ]
            )
        return response.Response(_practice_payload(PracticePlan.objects.prefetch_related("items").get(pk=plan.pk)))
