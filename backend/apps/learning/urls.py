from django.urls import path
from .views import MyCoursesView, ProgressView

urlpatterns = [
    path("learning/courses/", MyCoursesView.as_view(), name="learning-my-courses"),
    path("learning/courses", MyCoursesView.as_view()),
    path("learning/lessons/<int:lesson_id>/progress/", ProgressView.as_view()),
    path("learning/lessons/<int:lesson_id>/progress", ProgressView.as_view()),
]
