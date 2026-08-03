from django.urls import path
from .views import CourseDetailView, CourseListView

urlpatterns = [
    path("courses/", CourseListView.as_view(), name="course-list"),
    path("courses", CourseListView.as_view()),
    path("courses/<slug:slug>/", CourseDetailView.as_view(), name="course-detail"),
    path("courses/<slug:slug>", CourseDetailView.as_view()),
]
