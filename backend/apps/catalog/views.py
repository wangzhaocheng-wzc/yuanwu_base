from rest_framework import generics, permissions
from .models import Course
from .serializers import CourseSerializer


class CourseListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CourseSerializer
    queryset = Course.objects.filter(is_published=True).prefetch_related("lessons")


class CourseDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CourseSerializer
    queryset = Course.objects.filter(is_published=True).prefetch_related("lessons")
    lookup_field = "slug"

