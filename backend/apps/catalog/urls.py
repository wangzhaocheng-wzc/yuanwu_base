from django.urls import path
from .views import CourseDetailView, CourseListView

urlpatterns = [
    path("courses/", CourseListView.as_view()), path("courses", CourseListView.as_view()),
    path("courses/<slug:slug>/", CourseDetailView.as_view()), path("courses/<slug:slug>", CourseDetailView.as_view()),
]
