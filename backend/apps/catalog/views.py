from django.db.models import Prefetch, Q
from rest_framework import generics, permissions
from apps.entitlements.models import CourseGrant
from .models import Course, Lesson
from .serializers import CourseSerializer


published_courses = Course.objects.filter(is_published=True).prefetch_related(
    Prefetch("lessons", queryset=Lesson.objects.filter(is_published=True))
)


class CourseListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CourseSerializer
    queryset = published_courses


class CourseDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CourseSerializer
    lookup_field = "slug"

    def get_queryset(self):
        visible = Q(is_published=True)
        if self.request.user.is_authenticated:
            granted_course_ids = CourseGrant.objects.effective().filter(
                user=self.request.user
            ).values("course_id")
            visible |= Q(id__in=granted_course_ids)
        return Course.objects.filter(visible).prefetch_related(
            Prefetch("lessons", queryset=Lesson.objects.filter(is_published=True))
        )
