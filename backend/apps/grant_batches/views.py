from io import BytesIO

from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from openpyxl import Workbook
from rest_framework import permissions, response, status, views

from apps.accounts.models import User
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant

from .models import GrantBatch
from .services import (
    BatchValidationError,
    batch_summary,
    create_preview_batch,
    execute_preview_batch,
    parse_valid_until,
    revoke_batch,
)


class IsOperationsStaff(permissions.BasePermission):
    message = "仅运营人员可以访问运营后台。"

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


def _batch_payload(batch, *, include_rows=False):
    payload = {
        "id": batch.id,
        "batch_no": batch.batch_no,
        "name": batch.name,
        "status": batch.status,
        "source_filename": batch.source_filename,
        "valid_from": batch.valid_from,
        "valid_until": batch.valid_until,
        "summary": batch_summary(batch),
        "result": {
            "granted": batch.granted_count,
            "pending_claim": batch.pending_claim_count,
        },
        "created_at": batch.created_at,
        "created_by": batch.created_by.email,
        "executed_at": batch.executed_at,
        "executed_by": batch.executed_by.email if batch.executed_by else None,
        "revoked_at": batch.revoked_at,
        "revoke_reason": batch.revoke_reason,
        "courses": [
            {"id": item.course_id, "title": item.course.title}
            for item in batch.batch_courses.all()
        ],
    }
    if include_rows:
        payload["rows"] = [
            {
                "id": row.id,
                "row_number": row.row_number,
                "display_name": row.display_name,
                "phone": row.phone_normalized,
                "email": row.email_normalized,
                "matched_user": row.matched_user.email if row.matched_user_id else None,
                "status": row.status,
                "error_code": row.error_code,
                "error_message": row.error_message,
                "notification_status": row.notification_status,
            }
            for row in batch.rows.all()
        ]
    return payload


class GrantBatchPreviewView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def post(self, request):
        try:
            batch = create_preview_batch(
                operator=request.user,
                name=request.data.get("name", ""),
                course_ids=request.data.get("course_ids"),
                uploaded_file=request.FILES.get("file"),
                valid_until=parse_valid_until(request.data.get("valid_until")),
            )
        except BatchValidationError as error:
            return response.Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return response.Response(
            {
                "id": batch.id,
                "batch_no": batch.batch_no,
                "status": batch.status,
                "summary": batch_summary(batch),
            },
            status=status.HTTP_201_CREATED,
        )


class GrantBatchListView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def get(self, request):
        batches = GrantBatch.objects.select_related("created_by", "executed_by").prefetch_related(
            "batch_courses__course"
        ).order_by("-created_at")[:100]
        return response.Response([_batch_payload(batch) for batch in batches])


class GrantBatchDetailView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def get(self, request, batch_id):
        batch = get_object_or_404(
            GrantBatch.objects.select_related("created_by", "executed_by").prefetch_related(
                "batch_courses__course",
                "rows__matched_user",
            ),
            pk=batch_id,
        )
        return response.Response(_batch_payload(batch, include_rows=True))


class OperationsCourseListView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def get(self, request):
        courses = Course.objects.annotate(grant_count=Count("course_grants")).order_by("-grant_count", "id")
        return response.Response(
            [
                {
                    "id": course.id,
                    "title": course.title,
                    "slug": course.slug,
                    "is_published": course.is_published,
                    "is_free": course.is_free,
                    "price_fen": course.price_fen,
                    "grant_count": course.grant_count,
                }
                for course in courses
            ]
        )


class OperationsLearnerListView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        now = timezone.now()
        learners = User.objects.annotate(
            active_grant_count=Count(
                "course_grants",
                filter=(
                    Q(course_grants__status=CourseGrant.Status.ACTIVE)
                    & Q(course_grants__valid_from__lte=now)
                    & (Q(course_grants__valid_until__isnull=True) | Q(course_grants__valid_until__gt=now))
                ),
                distinct=True,
            )
        ).order_by("-date_joined", "id")
        if query:
            learners = learners.filter(
                Q(email__icontains=query)
                | Q(phone__icontains=query)
                | Q(display_name__icontains=query)
            )
        return response.Response(
            [
                {
                    "id": learner.id,
                    "email": learner.email,
                    "phone": learner.phone,
                    "display_name": learner.display_name,
                    "active_grant_count": learner.active_grant_count,
                    "joined_at": learner.date_joined,
                }
                for learner in learners[:50]
            ]
        )


class OperationsGrantListView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def get(self, request):
        grants = CourseGrant.objects.select_related("course", "user", "pending_identity").order_by("-created_at", "-id")
        course_id = request.query_params.get("course_id", "").strip()
        if course_id:
            try:
                grants = grants.filter(course_id=int(course_id))
            except ValueError:
                return response.Response({"detail": "课程筛选条件不正确。"}, status=status.HTTP_400_BAD_REQUEST)
        query = request.query_params.get("q", "").strip()
        if query:
            grants = grants.filter(
                Q(user__email__icontains=query)
                | Q(user__phone__icontains=query)
                | Q(pending_identity__normalized_value__icontains=query)
                | Q(course__title__icontains=query)
                | Q(source_reference__icontains=query)
            )
        return response.Response(
            [
                {
                    "id": grant.id,
                    "course": {"id": grant.course_id, "title": grant.course.title},
                    "owner": (
                        {"type": "user", "value": grant.user.email}
                        if grant.user_id
                        else {
                            "type": grant.pending_identity.identity_type,
                            "value": grant.pending_identity.normalized_value,
                        }
                    ),
                    "status": grant.status,
                    "source_type": grant.source_type,
                    "source_reference": grant.source_reference,
                    "valid_until": grant.valid_until,
                    "created_at": grant.created_at,
                }
                for grant in grants[:100]
            ]
        )


class GrantBatchTemplateView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def get(self, request):
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "学员名单"
        worksheet.append(["姓名", "手机号", "邮箱"])
        worksheet.freeze_panes = "A2"
        worksheet.column_dimensions["A"].width = 18
        worksheet.column_dimensions["B"].width = 20
        worksheet.column_dimensions["C"].width = 30
        output = BytesIO()
        workbook.save(output)
        result = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        result["Content-Disposition"] = 'attachment; filename="learner-import-template.xlsx"'
        return result


class GrantBatchExecuteView(views.APIView):
    permission_classes = [IsOperationsStaff]

    def post(self, request, batch_id):
        get_object_or_404(GrantBatch, pk=batch_id)
        try:
            batch, result = execute_preview_batch(batch_id=batch_id, operator=request.user)
        except BatchValidationError as error:
            return response.Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return response.Response(
            {
                "id": batch.id,
                "batch_no": batch.batch_no,
                "status": batch.status,
                "result": result,
                "summary": batch_summary(batch),
            }
        )


class IsSuperuser(permissions.BasePermission):
    message = "仅超级管理员可以撤销批次。"

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)


class GrantBatchRevokeView(views.APIView):
    permission_classes = [IsSuperuser]

    def post(self, request, batch_id):
        get_object_or_404(GrantBatch, pk=batch_id)
        try:
            batch, result = revoke_batch(
                batch_id=batch_id,
                operator=request.user,
                reason=request.data.get("reason", ""),
            )
        except BatchValidationError as error:
            return response.Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return response.Response(
            {
                "id": batch.id,
                "batch_no": batch.batch_no,
                "status": batch.status,
                "result": result,
            }
        )
