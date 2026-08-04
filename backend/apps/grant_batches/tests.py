from io import BytesIO
import json
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from openpyxl import Workbook

from apps.accounts.models import AccountIdentity, User
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant, PendingIdentity
from apps.entitlements.services import grant_course_access
from .models import GrantBatch, GrantBatchGrant, GrantBatchRow


def workbook_upload(rows):
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["姓名", "手机号", "邮箱"])
    for row in rows:
        sheet.append(row)
    content = BytesIO()
    workbook.save(content)
    return SimpleUploadedFile(
        "学员名单.xlsx",
        content.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


class GrantBatchPreviewApiTests(APITestCase):
    def setUp(self):
        self.operator = User.objects.create_user(
            username="ops-preview",
            email="ops-preview@example.com",
            password="secure-pass-2026",
            is_staff=True,
        )
        self.course = Course.objects.create(
            title="批量开课测试课程",
            slug="grant-batch-preview-test",
            is_published=True,
        )
        self.client.force_authenticate(self.operator)

    def test_preview_records_validation_results_without_creating_course_grants(self):
        response = self.client.post(
            "/api/ops/grant-batches/preview/",
            {
                "name": "八月直播回放学员",
                "course_ids": json.dumps([self.course.id]),
                "file": workbook_upload([
                    ["王同学", "13800138000", "learner@example.com"],
                    ["重复手机号", "13800138000", "another@example.com"],
                ]),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "previewed")
        self.assertEqual(response.data["summary"], {
            "total_rows": 2,
            "valid_rows": 1,
            "invalid_rows": 0,
            "conflict_rows": 0,
            "duplicate_rows": 1,
        })
        self.assertEqual(CourseGrant.objects.count(), 0)
        batch = GrantBatch.objects.get(pk=response.data["id"])
        self.assertEqual(batch.batch_courses.get().course, self.course)
        self.assertEqual(batch.rows.get(row_number=2).status, GrantBatchRow.Status.READY)
        self.assertEqual(batch.rows.get(row_number=3).status, GrantBatchRow.Status.DUPLICATE)

    def test_non_staff_user_cannot_access_operations_endpoints(self):
        learner = User.objects.create_user(
            username="not-ops",
            email="not-ops@example.com",
            password="secure-pass-2026",
        )
        self.client.force_authenticate(learner)

        response = self.client.get("/api/ops/grant-batches/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_conflicting_verified_identities_are_previewed_but_never_granted(self):
        phone_owner = User.objects.create_user(
            username="phone-owner",
            email="phone-owner@example.com",
            password="secure-pass-2026",
        )
        email_owner = User.objects.create_user(
            username="email-owner",
            email="email-owner@example.com",
            password="secure-pass-2026",
        )
        AccountIdentity.objects.create(
            user=phone_owner,
            identity_type=AccountIdentity.Type.PHONE,
            normalized_value="+8613800138000",
            verified_at=timezone.now(),
        )
        AccountIdentity.objects.create(
            user=email_owner,
            identity_type=AccountIdentity.Type.EMAIL,
            normalized_value="conflict@example.com",
            verified_at=timezone.now(),
        )
        response = self.client.post(
            "/api/ops/grant-batches/preview/",
            {
                "name": "冲突身份名单",
                "course_ids": json.dumps([self.course.id]),
                "file": workbook_upload([["冲突学员", "13800138000", "conflict@example.com"]]),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["summary"]["conflict_rows"], 1)
        batch = GrantBatch.objects.get(pk=response.data["id"])
        self.assertEqual(batch.rows.get().status, GrantBatchRow.Status.CONFLICT)

        executed = self.client.post(f"/api/ops/grant-batches/{batch.id}/execute/", {}, format="json")

        self.assertEqual(executed.status_code, status.HTTP_200_OK)
        self.assertEqual(executed.data["result"], {"granted": 0, "pending_claim": 0})
        self.assertEqual(CourseGrant.objects.count(), 0)


class GrantBatchExecutionApiTests(APITestCase):
    def setUp(self):
        self.operator = User.objects.create_user(
            username="ops-execute",
            email="ops-execute@example.com",
            password="secure-pass-2026",
            is_staff=True,
        )
        self.existing_learner = User.objects.create_user(
            username="existing-learner",
            email="existing@example.com",
            password="secure-pass-2026",
        )
        AccountIdentity.objects.create(
            user=self.existing_learner,
            identity_type=AccountIdentity.Type.EMAIL,
            normalized_value="existing@example.com",
            verified_at=timezone.now(),
            is_primary=True,
        )
        self.course = Course.objects.create(
            title="执行测试课程",
            slug="grant-batch-execution-test",
            is_published=True,
        )
        self.client.force_authenticate(self.operator)

    def _preview_batch(self):
        response = self.client.post(
            "/api/ops/grant-batches/preview/",
            {
                "name": "八月回放补开",
                "course_ids": json.dumps([self.course.id]),
                "file": workbook_upload([
                    ["已注册学员", "13800138000", "existing@example.com"],
                    ["待认领学员", "13900139000", "pending@example.com"],
                ]),
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        return response.data["id"]

    def test_execute_grants_existing_user_and_creates_claims_idempotently(self):
        batch_id = self._preview_batch()

        first_execution = self.client.post(f"/api/ops/grant-batches/{batch_id}/execute/", {}, format="json")

        self.assertEqual(first_execution.status_code, status.HTTP_200_OK)
        self.assertEqual(first_execution.data["status"], "completed")
        self.assertEqual(first_execution.data["result"], {"granted": 1, "pending_claim": 2})
        self.assertEqual(CourseGrant.objects.count(), 3)
        self.assertEqual(GrantBatchGrant.objects.count(), 3)
        self.assertEqual(
            CourseGrant.objects.filter(user=self.existing_learner, status=CourseGrant.Status.ACTIVE).count(),
            1,
        )
        self.assertEqual(
            CourseGrant.objects.filter(status=CourseGrant.Status.PENDING).count(),
            2,
        )
        batch = GrantBatch.objects.get(pk=batch_id)
        self.assertEqual(batch.rows.get(row_number=2).status, GrantBatchRow.Status.GRANTED)
        self.assertEqual(batch.rows.get(row_number=3).status, GrantBatchRow.Status.PENDING_CLAIM)

        repeated_execution = self.client.post(f"/api/ops/grant-batches/{batch_id}/execute/", {}, format="json")

        self.assertEqual(repeated_execution.status_code, status.HTTP_200_OK)
        self.assertEqual(CourseGrant.objects.count(), 3)
        self.assertEqual(GrantBatchGrant.objects.count(), 3)

    def test_only_superuser_can_revoke_batch_grants_without_touching_other_sources(self):
        batch_id = self._preview_batch()
        self.client.post(f"/api/ops/grant-batches/{batch_id}/execute/", {}, format="json")
        CourseGrant.objects.create(
            user=self.existing_learner,
            course=self.course,
            source_type=CourseGrant.Source.WEBSITE,
            source_reference="order-2026-001",
            idempotency_key="order-2026-001:course",
            status=CourseGrant.Status.ACTIVE,
        )

        forbidden = self.client.post(
            f"/api/ops/grant-batches/{batch_id}/revoke/",
            {"reason": "名单导入有误"},
            format="json",
        )
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        superuser = User.objects.create_superuser(
            username="root-operator",
            email="root-operator@example.com",
            password="secure-pass-2026",
        )
        self.client.force_authenticate(superuser)
        revoked = self.client.post(
            f"/api/ops/grant-batches/{batch_id}/revoke/",
            {"reason": "名单导入有误"},
            format="json",
        )

        self.assertEqual(revoked.status_code, status.HTTP_200_OK)
        self.assertEqual(revoked.data["status"], "revoked")
        self.assertEqual(revoked.data["result"], {"revoked": 3})
        self.assertEqual(
            CourseGrant.objects.filter(
                batch_grants__batch_row__batch_id=batch_id,
                status=CourseGrant.Status.REVOKED,
            ).count(),
            3,
        )
        self.assertEqual(
            CourseGrant.objects.filter(
                source_type=CourseGrant.Source.WEBSITE,
                status=CourseGrant.Status.ACTIVE,
            ).count(),
            1,
        )

    def test_operations_staff_can_view_batch_history_and_row_level_results(self):
        batch_id = self._preview_batch()
        self.client.post(f"/api/ops/grant-batches/{batch_id}/execute/", {}, format="json")

        history = self.client.get("/api/ops/grant-batches/")
        detail = self.client.get(f"/api/ops/grant-batches/{batch_id}/")

        self.assertEqual(history.status_code, status.HTTP_200_OK)
        self.assertEqual(history.data[0]["id"], batch_id)
        self.assertEqual(history.data[0]["summary"], {
            "total_rows": 2,
            "valid_rows": 2,
            "invalid_rows": 0,
            "conflict_rows": 0,
            "duplicate_rows": 0,
        })
        self.assertEqual(detail.status_code, status.HTTP_200_OK)
        self.assertEqual(detail.data["courses"], [{"id": self.course.id, "title": self.course.title}])
        self.assertEqual(len(detail.data["rows"]), 2)
        self.assertEqual(detail.data["rows"][0]["status"], "granted")
        self.assertEqual(detail.data["rows"][1]["status"], "pending_claim")

    def test_operations_staff_can_query_courses_learners_and_grants(self):
        batch_id = self._preview_batch()
        self.client.post(f"/api/ops/grant-batches/{batch_id}/execute/", {}, format="json")

        courses = self.client.get("/api/ops/courses/")
        learners = self.client.get("/api/ops/learners/?q=existing@example.com")
        grants = self.client.get(f"/api/ops/grants/?course_id={self.course.id}")

        self.assertEqual(courses.status_code, status.HTTP_200_OK)
        self.assertEqual(courses.data[0]["id"], self.course.id)
        self.assertEqual(courses.data[0]["grant_count"], 3)
        self.assertEqual(learners.status_code, status.HTTP_200_OK)
        self.assertEqual(learners.data[0]["email"], "existing@example.com")
        self.assertEqual(learners.data[0]["active_grant_count"], 1)
        self.assertEqual(grants.status_code, status.HTTP_200_OK)
        self.assertEqual(len(grants.data), 3)

    def test_operations_staff_can_download_xlsx_template(self):
        response = self.client.get("/api/ops/grant-batches/template/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        # The public API is the file bytes, so open the returned workbook just
        # as an operator's spreadsheet app would.
        from openpyxl import load_workbook
        template = load_workbook(BytesIO(response.content), read_only=True, data_only=True)
        self.assertEqual(list(next(template.active.iter_rows(values_only=True))), ["姓名", "手机号", "邮箱"])


class ManualGrantApiTests(APITestCase):
    def setUp(self):
        self.superuser = User.objects.create_superuser(
            username="manual-grant-root",
            email="manual-grant-root@example.com",
            password="secure-pass-2026",
        )
        self.staff_user = User.objects.create_user(
            username="manual-grant-staff",
            email="manual-grant-staff@example.com",
            password="secure-pass-2026",
            is_staff=True,
        )
        self.learner = User.objects.create_user(
            username="manual-grant-learner",
            email="manual-grant-learner@example.com",
            password="secure-pass-2026",
        )
        AccountIdentity.objects.create(
            user=self.learner,
            identity_type=AccountIdentity.Type.EMAIL,
            normalized_value="learner@example.com",
            verified_at=timezone.now(),
            is_primary=True,
        )
        self.course = Course.objects.create(
            title="单个授权测试课程",
            slug="manual-grant-course",
            is_published=True,
        )
        self.second_course = Course.objects.create(
            title="单个授权第二门课程",
            slug="manual-grant-course-two",
            is_published=True,
        )
        self.client.force_authenticate(self.superuser)

    def _payload(self, **overrides):
        payload = {
            "identity_type": "email",
            "identity_value": "learner@example.com",
            "course_ids": [self.course.id],
            "operation_id": "manual-grant-operation-001",
        }
        payload.update(overrides)
        return payload

    def test_superuser_can_grant_multiple_published_courses_to_verified_identity_idempotently(self):
        payload = self._payload(course_ids=[self.course.id, self.second_course.id])

        created = self.client.post("/api/ops/manual-grants/", payload, format="json")
        repeated = self.client.post("/api/ops/manual-grants/", payload, format="json")

        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(created.data["result"], {"granted": 2, "pending_claim": 0})
        self.assertEqual(repeated.status_code, status.HTTP_200_OK)
        self.assertEqual(repeated.data["result"], {"granted": 0, "pending_claim": 0})
        grants = CourseGrant.objects.filter(user=self.learner, source_type=CourseGrant.Source.ADMIN)
        self.assertEqual(grants.count(), 2)
        self.assertTrue(all(grant.status == CourseGrant.Status.ACTIVE for grant in grants))

    def test_unregistered_identity_receives_a_180_day_pending_manual_grant(self):
        before = timezone.now()
        created = self.client.post(
            "/api/ops/manual-grants/",
            self._payload(
                identity_value="pending-learner@example.com",
                operation_id="manual-grant-operation-pending",
            ),
            format="json",
        )

        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(created.data["result"], {"granted": 0, "pending_claim": 1})
        grant = CourseGrant.objects.get(source_type=CourseGrant.Source.ADMIN)
        self.assertEqual(grant.status, CourseGrant.Status.PENDING)
        self.assertEqual(grant.pending_identity.identity_type, PendingIdentity.Type.EMAIL)
        self.assertGreaterEqual(grant.pending_identity.expires_at, before + timedelta(days=179))

    def test_existing_non_admin_access_requires_explicit_confirmation_before_manual_grant(self):
        CourseGrant.objects.create(
            user=self.learner,
            course=self.course,
            source_type=CourseGrant.Source.WEBSITE,
            source_reference="order-manual-grant-test",
            idempotency_key="order-manual-grant-test:course",
            status=CourseGrant.Status.ACTIVE,
        )

        confirmation_required = self.client.post("/api/ops/manual-grants/", self._payload(), format="json")
        confirmed = self.client.post(
            "/api/ops/manual-grants/",
            self._payload(confirm_existing_access=True),
            format="json",
        )

        self.assertEqual(confirmation_required.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(confirmation_required.data["code"], "EXISTING_ACCESS_CONFIRMATION_REQUIRED")
        self.assertEqual(confirmation_required.data["existing_access"][0]["source_types"], ["website"])
        self.assertEqual(confirmed.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            CourseGrant.objects.filter(user=self.learner, course=self.course, source_type=CourseGrant.Source.ADMIN).count(),
            1,
        )

    def test_existing_effective_manual_grant_must_be_revoked_before_a_new_one_is_created(self):
        first = self.client.post("/api/ops/manual-grants/", self._payload(), format="json")
        second = self.client.post(
            "/api/ops/manual-grants/",
            self._payload(operation_id="manual-grant-operation-002", confirm_existing_access=True),
            format="json",
        )

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(second.data["code"], "EFFECTIVE_MANUAL_GRANT_EXISTS")
        self.assertEqual(
            CourseGrant.objects.filter(user=self.learner, course=self.course, source_type=CourseGrant.Source.ADMIN).count(),
            1,
        )

    def test_only_superusers_can_create_or_revoke_manual_grants_and_revocation_preserves_other_sources(self):
        created = self.client.post("/api/ops/manual-grants/", self._payload(), format="json")
        manual_grant_id = created.data["grants"][0]["id"]
        CourseGrant.objects.create(
            user=self.learner,
            course=self.course,
            source_type=CourseGrant.Source.FREE,
            source_reference="free-manual-grant-test",
            idempotency_key="free-manual-grant-test:course",
            status=CourseGrant.Status.ACTIVE,
        )

        self.client.force_authenticate(self.staff_user)
        list_response = self.client.get("/api/ops/manual-grants/")
        create_forbidden = self.client.post(
            "/api/ops/manual-grants/",
            self._payload(operation_id="manual-grant-operation-staff"),
            format="json",
        )
        revoke_forbidden = self.client.post(
            f"/api/ops/manual-grants/{manual_grant_id}/revoke/",
            {"reason": "录入错误"},
            format="json",
        )

        self.client.force_authenticate(self.superuser)
        revoked = self.client.post(
            f"/api/ops/manual-grants/{manual_grant_id}/revoke/",
            {"reason": "录入错误"},
            format="json",
        )

        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(create_forbidden.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(revoke_forbidden.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(revoked.status_code, status.HTTP_200_OK)
        self.assertEqual(revoked.data["status"], CourseGrant.Status.REVOKED)
        self.assertEqual(CourseGrant.objects.get(pk=manual_grant_id).status, CourseGrant.Status.REVOKED)
        self.assertEqual(
            CourseGrant.objects.get(source_type=CourseGrant.Source.FREE).status,
            CourseGrant.Status.ACTIVE,
        )
