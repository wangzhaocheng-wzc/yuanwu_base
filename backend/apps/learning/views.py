from django.utils import timezone
from rest_framework import permissions, response, views
from apps.catalog.models import Lesson
from apps.entitlements.models import CourseGrant
from apps.entitlements.services import user_has_course_access
from .models import LessonProgress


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


class ProgressView(views.APIView):
    def put(self, request, lesson_id):
        lesson = Lesson.objects.select_related("course").get(pk=lesson_id)
        if not lesson.is_published:
            return response.Response({"code": "LESSON_NOT_PUBLISHED"}, status=404)
        if not user_has_course_access(user=request.user, course=lesson.course) and not lesson.is_preview:
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        watched_seconds = max(0, int(request.data.get("watched_seconds", 0)))
        progress, _ = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
        progress.watched_seconds = max(progress.watched_seconds, watched_seconds)
        if lesson.duration_seconds and progress.watched_seconds / lesson.duration_seconds >= 0.9:
            progress.completed_at = timezone.now()
        progress.save(update_fields=("watched_seconds", "completed_at", "updated_at"))
        return response.Response({"lesson_id": lesson.id, "watched_seconds": progress.watched_seconds, "completed": bool(progress.completed_at)})
