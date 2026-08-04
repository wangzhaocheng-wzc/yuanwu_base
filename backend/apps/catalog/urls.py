from django.urls import path
from .views import CourseDetailView, CourseListView, FreeCourseClaimView

urlpatterns = [
    path("courses/", CourseListView.as_view(), name="course-list"),
    path("courses", CourseListView.as_view()),
    path("courses/<slug:slug>/", CourseDetailView.as_view(), name="course-detail"),
    path("courses/<slug:slug>", CourseDetailView.as_view()),
    path("courses/<slug:slug>/claim/", FreeCourseClaimView.as_view(), name="course-free-claim"),
    path("courses/<slug:slug>/claim", FreeCourseClaimView.as_view()),
]
