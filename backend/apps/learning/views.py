from django.utils import timezone
from rest_framework import permissions, response, views
from apps.catalog.models import Enrollment, Lesson
from .models import LessonProgress


class MyCoursesView(views.APIView):
    def get(self, request):
        active = [item for item in Enrollment.objects.select_related("course").filter(user=request.user) if item.active]
        return response.Response([{"id": item.course.id, "title": item.course.title, "slug": item.course.slug, "source": item.source} for item in active])


class ProgressView(views.APIView):
    def put(self, request, lesson_id):
        lesson = Lesson.objects.select_related("course").get(pk=lesson_id)
        if not any(item.active for item in Enrollment.objects.filter(user=request.user, course=lesson.course)) and not lesson.is_preview:
            return response.Response({"code": "NO_ACTIVE_ENROLLMENT"}, status=403)
        watched_seconds = max(0, int(request.data.get("watched_seconds", 0)))
        progress, _ = LessonProgress.objects.update_or_create(user=request.user, lesson=lesson, defaults={"watched_seconds": watched_seconds})
        if lesson.duration_seconds and watched_seconds / lesson.duration_seconds >= 0.9:
            progress.completed_at = timezone.now()
            progress.save(update_fields=("completed_at", "updated_at"))
        return response.Response({"lesson_id": lesson.id, "watched_seconds": progress.watched_seconds, "completed": bool(progress.completed_at)})

