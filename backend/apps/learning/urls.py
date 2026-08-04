from django.urls import path
from .views import LearningCourseDetailView, LessonPlaybackView, LessonPracticeView, MyCoursesView, ProgressView

urlpatterns = [
    path("learning/courses/", MyCoursesView.as_view(), name="learning-my-courses"),
    path("learning/courses", MyCoursesView.as_view()),
    path("learning/courses/<slug:slug>/", LearningCourseDetailView.as_view(), name="learning-course-detail"),
    path("learning/courses/<slug:slug>", LearningCourseDetailView.as_view()),
    path("learning/lessons/<int:lesson_id>/progress/", ProgressView.as_view(), name="learning-lesson-progress"),
    path("learning/lessons/<int:lesson_id>/progress", ProgressView.as_view()),
    path("learning/lessons/<int:lesson_id>/playback/", LessonPlaybackView.as_view(), name="learning-lesson-playback"),
    path("learning/lessons/<int:lesson_id>/playback", LessonPlaybackView.as_view()),
    path("learning/lessons/<int:lesson_id>/practice/", LessonPracticeView.as_view(), name="learning-lesson-practice"),
    path("learning/lessons/<int:lesson_id>/practice", LessonPracticeView.as_view()),
]
