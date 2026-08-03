from django.db.models import Prefetch
from rest_framework import generics, permissions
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
    queryset = published_courses
    lookup_field = "slug"
