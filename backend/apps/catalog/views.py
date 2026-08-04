from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, response, status, views
from apps.accounts.models import AccountIdentity
from apps.commerce.services import FreeCourseClaimError, claim_free_course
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


class FreeCourseClaimView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        course = get_object_or_404(Course, slug=slug, is_published=True, is_free=True)
        has_verified_email = request.user.identities.filter(
            identity_type=AccountIdentity.Type.EMAIL,
            verified_at__isnull=False,
        ).exists()
        if not has_verified_email:
            return response.Response(
                {"code": "EMAIL_VERIFICATION_REQUIRED", "detail": "请先验证邮箱后再领取课程。"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            order, grant, created = claim_free_course(user=request.user, course=course)
        except FreeCourseClaimError as error:
            return response.Response(
                {"code": "FREE_CLAIM_UNAVAILABLE", "detail": str(error)},
                status=status.HTTP_409_CONFLICT,
            )
        return response.Response(
            {
                "already_claimed": not created,
                "course": {"id": course.id, "slug": course.slug, "title": course.title},
                "grant_source": grant.source_type,
                "valid_until": grant.valid_until,
                "order": {
                    "order_no": order.order_no,
                    "amount_fen": order.amount_fen,
                    "status": order.status,
                },
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
