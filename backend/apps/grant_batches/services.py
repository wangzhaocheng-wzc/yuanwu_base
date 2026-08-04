"""Batch course-activation validation and execution services."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from openpyxl import load_workbook

from apps.accounts.models import AccountIdentity, normalize_identity_value
from apps.catalog.models import Course
from apps.entitlements.models import CourseGrant
from apps.entitlements.services import grant_course_access, revoke_course_grant

from .models import GrantBatch, GrantBatchCourse, GrantBatchGrant, GrantBatchRow


REQUIRED_HEADERS = ("姓名", "手机号", "邮箱")
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_DATA_ROWS = 10_000


class BatchValidationError(ValueError):
    """An input error that can be safely returned to an operations user."""


@dataclass(frozen=True)
class ParsedRow:
    row_number: int
    display_name: str
    phone: str
    email: str
    status: str
    error_code: str = ""
    error_message: str = ""


def _is_valid_mainland_phone(value: str) -> bool:
    return (
        value.startswith("+86")
        and len(value) == 14
        and value[3] == "1"
        and value[3:].isdigit()
    )


def _is_valid_email(value: str) -> bool:
    if not value:
        return False
    try:
        validate_email(value)
    except ValidationError:
        return False
    return True


def _cell_text(value) -> str:
    return "" if value is None else str(value).strip()


def _load_rows(file_bytes: bytes) -> list[tuple]:
    try:
        workbook = load_workbook(BytesIO(file_bytes), read_only=True, data_only=True)
    except Exception as error:  # openpyxl exposes several parser exception types.
        raise BatchValidationError("无法读取 Excel 文件，请上传有效的 .xlsx 模板。") from error

    try:
        worksheet = workbook.active
        rows = worksheet.iter_rows(values_only=True)
        header = next(rows, None)
        if not header:
            raise BatchValidationError("导入文件为空，请使用下载的模板。")
        normalized_headers = [_cell_text(value) for value in header]
        missing_headers = [item for item in REQUIRED_HEADERS if item not in normalized_headers]
        if missing_headers:
            raise BatchValidationError(f"模板缺少列：{'、'.join(missing_headers)}。")
        header_positions = {name: normalized_headers.index(name) for name in REQUIRED_HEADERS}
        data_rows = list(rows)
    finally:
        workbook.close()

    if len(data_rows) > MAX_DATA_ROWS:
        raise BatchValidationError(f"一次最多导入 {MAX_DATA_ROWS} 名学员。")
    return [
        (
            index + 2,
            _cell_text(row[header_positions["姓名"]]) if len(row) > header_positions["姓名"] else "",
            _cell_text(row[header_positions["手机号"]]) if len(row) > header_positions["手机号"] else "",
            _cell_text(row[header_positions["邮箱"]]) if len(row) > header_positions["邮箱"] else "",
        )
        for index, row in enumerate(data_rows)
        if any(_cell_text(value) for value in row)
    ]


def _parse_rows(file_bytes: bytes) -> list[ParsedRow]:
    parsed_rows: list[ParsedRow] = []
    seen_identities: set[tuple[str, str]] = set()

    for row_number, display_name, phone_raw, email_raw in _load_rows(file_bytes):
        phone = normalize_identity_value(AccountIdentity.Type.PHONE, phone_raw) if phone_raw else ""
        email = normalize_identity_value(AccountIdentity.Type.EMAIL, email_raw) if email_raw else ""
        error_code = ""
        error_message = ""
        status = GrantBatchRow.Status.READY

        if len(display_name) > 30:
            status = GrantBatchRow.Status.INVALID
            error_code = "NAME_TOO_LONG"
            error_message = "姓名不能超过30个字符。"
        elif not phone and not email:
            status = GrantBatchRow.Status.INVALID
            error_code = "IDENTITY_REQUIRED"
            error_message = "手机号和邮箱至少填写一项。"
        elif phone_raw and not _is_valid_mainland_phone(phone):
            status = GrantBatchRow.Status.INVALID
            error_code = "INVALID_PHONE"
            error_message = "请输入有效的中国大陆手机号。"
        elif email_raw and not _is_valid_email(email):
            status = GrantBatchRow.Status.INVALID
            error_code = "INVALID_EMAIL"
            error_message = "请输入有效邮箱。"

        identities = {
            (AccountIdentity.Type.PHONE, phone) if phone else None,
            (AccountIdentity.Type.EMAIL, email) if email else None,
        }
        identities.discard(None)
        if status == GrantBatchRow.Status.READY and identities & seen_identities:
            status = GrantBatchRow.Status.DUPLICATE
            error_code = "DUPLICATE_IDENTITY"
            error_message = "手机号或邮箱与前一行重复。"
        elif status == GrantBatchRow.Status.READY:
            seen_identities.update(identities)

        parsed_rows.append(
            ParsedRow(
                row_number=row_number,
                display_name=display_name,
                phone=phone,
                email=email,
                status=status,
                error_code=error_code,
                error_message=error_message,
            )
        )
    return parsed_rows


def parse_course_ids(raw_course_ids) -> list[int]:
    if isinstance(raw_course_ids, str):
        try:
            raw_course_ids = json.loads(raw_course_ids)
        except json.JSONDecodeError as error:
            raise BatchValidationError("课程列表格式不正确。") from error
    if not isinstance(raw_course_ids, list) or not raw_course_ids:
        raise BatchValidationError("请至少选择一门已发布课程。")
    if not all(isinstance(item, int) and item > 0 for item in raw_course_ids):
        raise BatchValidationError("课程列表格式不正确。")
    if len(raw_course_ids) != len(set(raw_course_ids)):
        raise BatchValidationError("课程不能重复选择。")
    return raw_course_ids


def parse_valid_until(raw_value):
    if raw_value in (None, ""):
        return None
    if not isinstance(raw_value, str):
        raise BatchValidationError("有效期格式不正确。")
    parsed = parse_datetime(raw_value)
    if parsed is None:
        try:
            parsed = datetime.strptime(raw_value, "%Y-%m-%d")
            parsed = parsed.replace(hour=23, minute=59, second=59)
        except ValueError as error:
            raise BatchValidationError("有效期格式不正确。") from error
    if timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
    if parsed <= timezone.now():
        raise BatchValidationError("有效期必须晚于当前时间。")
    return parsed


def _matched_users(rows: list[ParsedRow]) -> dict[tuple[str, str], int]:
    phones = set()
    emails = set()
    for row in rows:
        if row.status != GrantBatchRow.Status.READY:
            continue
        if row.phone:
            phones.add(row.phone)
        if row.email:
            emails.add(row.email)
    lookup = Q()
    if phones:
        lookup |= Q(identity_type=AccountIdentity.Type.PHONE, normalized_value__in=phones)
    if emails:
        lookup |= Q(identity_type=AccountIdentity.Type.EMAIL, normalized_value__in=emails)
    if not (phones or emails):
        return {}
    identities = AccountIdentity.objects.filter(verified_at__isnull=False).filter(lookup).only(
        "identity_type", "normalized_value", "user_id"
    )
    return {
        (identity.identity_type, identity.normalized_value): identity.user_id
        for identity in identities
    }


@transaction.atomic
def create_preview_batch(*, operator, name: str, course_ids, uploaded_file, valid_until=None) -> GrantBatch:
    name = (name or "").strip()
    if not name or len(name) > 120:
        raise BatchValidationError("批次名称不能为空且不能超过120个字符。")
    if not uploaded_file or not getattr(uploaded_file, "name", "").lower().endswith(".xlsx"):
        raise BatchValidationError("请上传 .xlsx 格式的学员名单。")
    file_bytes = uploaded_file.read()
    if not file_bytes:
        raise BatchValidationError("导入文件为空，请使用下载的模板。")
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise BatchValidationError("导入文件不能超过5MB。")

    course_ids = parse_course_ids(course_ids)
    courses = list(Course.objects.filter(id__in=course_ids, is_published=True).order_by("id"))
    if len(courses) != len(course_ids):
        raise BatchValidationError("只能选择存在且已发布的课程。")
    rows = _parse_rows(file_bytes)
    if not rows:
        raise BatchValidationError("导入文件没有学员数据。")

    identity_users = _matched_users(rows)
    batch = GrantBatch.objects.create(
        name=name,
        source_filename=uploaded_file.name[:255],
        source_digest=hashlib.sha256(file_bytes).hexdigest(),
        valid_until=valid_until,
        total_rows=len(rows),
        created_by=operator,
    )
    GrantBatchCourse.objects.bulk_create(
        [GrantBatchCourse(batch=batch, course=course) for course in courses]
    )
    batch_rows = []
    for row in rows:
        status = row.status
        error_code = row.error_code
        error_message = row.error_message
        matched_user_id = None
        if status == GrantBatchRow.Status.READY:
            matched_user_ids = {
                user_id
                for identity_type, normalized_value in (
                    (AccountIdentity.Type.PHONE, row.phone),
                    (AccountIdentity.Type.EMAIL, row.email),
                )
                if normalized_value and (user_id := identity_users.get((identity_type, normalized_value)))
            }
            if len(matched_user_ids) > 1:
                status = GrantBatchRow.Status.CONFLICT
                error_code = "IDENTITY_CONFLICT"
                error_message = "手机号和邮箱分别属于不同账号，无法自动开课。"
            elif matched_user_ids:
                matched_user_id = matched_user_ids.pop()
        batch_rows.append(
            GrantBatchRow(
                batch=batch,
                row_number=row.row_number,
                display_name=row.display_name,
                phone_normalized=row.phone,
                email_normalized=row.email,
                matched_user_id=matched_user_id,
                status=status,
                error_code=error_code,
                error_message=error_message,
            )
        )
    GrantBatchRow.objects.bulk_create(batch_rows)

    batch.valid_rows = sum(1 for row in batch_rows if row.status == GrantBatchRow.Status.READY)
    batch.invalid_rows = sum(1 for row in batch_rows if row.status == GrantBatchRow.Status.INVALID)
    batch.conflict_rows = sum(1 for row in batch_rows if row.status == GrantBatchRow.Status.CONFLICT)
    batch.duplicate_rows = sum(1 for row in batch_rows if row.status == GrantBatchRow.Status.DUPLICATE)
    batch.save(
        update_fields=("valid_rows", "invalid_rows", "conflict_rows", "duplicate_rows", "updated_at")
    )
    return batch


def batch_summary(batch: GrantBatch) -> dict:
    return {
        "total_rows": batch.total_rows,
        "valid_rows": batch.valid_rows,
        "invalid_rows": batch.invalid_rows,
        "conflict_rows": batch.conflict_rows,
        "duplicate_rows": batch.duplicate_rows,
    }


def _direct_identity_for_row(row: GrantBatchRow):
    """Return a verified identity for the preview-matched user, if still present."""
    for identity_type, normalized_value in (
        (AccountIdentity.Type.EMAIL, row.email_normalized),
        (AccountIdentity.Type.PHONE, row.phone_normalized),
    ):
        if not normalized_value:
            continue
        identity = AccountIdentity.objects.filter(
            user_id=row.matched_user_id,
            identity_type=identity_type,
            normalized_value=normalized_value,
            verified_at__isnull=False,
        ).first()
        if identity:
            return identity_type, normalized_value
    raise BatchValidationError("学员身份已变化，请重新创建批次预览。")


def _batch_grant_idempotency_key(*, batch: GrantBatch, row: GrantBatchRow, course: Course, identity_type: str) -> str:
    return f"grant-batch:{batch.idempotency_key}:row:{row.id}:course:{course.id}:identity:{identity_type}"


@transaction.atomic
def execute_preview_batch(*, batch_id: int, operator) -> tuple[GrantBatch, dict]:
    batch = GrantBatch.objects.select_for_update().get(pk=batch_id)
    if batch.status == GrantBatch.Status.REVOKED:
        raise BatchValidationError("已撤销批次不能再次执行。")

    courses = [item.course for item in batch.batch_courses.select_related("course").order_by("course_id")]
    rows = list(
        batch.rows.select_for_update().select_related("matched_user").order_by("row_number")
    )
    granted_count = 0
    pending_claim_count = 0
    for row in rows:
        if row.status not in (
            GrantBatchRow.Status.READY,
            GrantBatchRow.Status.GRANTED,
            GrantBatchRow.Status.PENDING_CLAIM,
        ):
            continue

        if row.matched_user_id:
            identities = [_direct_identity_for_row(row)]
        else:
            identities = [
                (identity_type, normalized_value)
                for identity_type, normalized_value in (
                    (AccountIdentity.Type.PHONE, row.phone_normalized),
                    (AccountIdentity.Type.EMAIL, row.email_normalized),
                )
                if normalized_value
            ]
        row_grants = []
        for course in courses:
            for identity_type, normalized_value in identities:
                grant, created = grant_course_access(
                    course=course,
                    identity_type=identity_type,
                    identity_value=normalized_value,
                    source_type=CourseGrant.Source.LIVE_BATCH,
                    source_reference=f"grant-batch:{batch.id}",
                    idempotency_key=_batch_grant_idempotency_key(
                        batch=batch,
                        row=row,
                        course=course,
                        identity_type=identity_type,
                    ),
                    valid_until=batch.valid_until,
                    operator=operator,
                    claim_window=timedelta(seconds=batch.claim_window_seconds),
                )
                GrantBatchGrant.objects.get_or_create(
                    batch_row=row,
                    course=course,
                    identity_type=identity_type,
                    defaults={"course_grant": grant},
                )
                row_grants.append(grant)
                if created:
                    if grant.status == CourseGrant.Status.ACTIVE:
                        granted_count += 1
                    else:
                        pending_claim_count += 1

        if row_grants and all(grant.status == CourseGrant.Status.ACTIVE for grant in row_grants):
            row.status = GrantBatchRow.Status.GRANTED
        elif any(grant.status == CourseGrant.Status.PENDING for grant in row_grants):
            row.status = GrantBatchRow.Status.PENDING_CLAIM
        else:
            row.status = GrantBatchRow.Status.FAILED
            row.error_code = "GRANT_NOT_ACTIVE"
            row.error_message = "授权已失效，请新建批次后重新开课。"
        row.notification_status = GrantBatchRow.NotificationStatus.PENDING
        if row.status != GrantBatchRow.Status.FAILED:
            row.error_code = ""
            row.error_message = ""
        row.save(
            update_fields=("status", "notification_status", "error_code", "error_message", "updated_at")
        )

    if batch.executed_at is None:
        batch.executed_at = timezone.now()
        batch.executed_by = operator
    batch.granted_count = GrantBatchGrant.objects.filter(
        batch_row__batch=batch,
        course_grant__status=CourseGrant.Status.ACTIVE,
    ).count()
    batch.pending_claim_count = GrantBatchGrant.objects.filter(
        batch_row__batch=batch,
        course_grant__status=CourseGrant.Status.PENDING,
    ).count()
    batch.status = GrantBatch.Status.COMPLETED
    batch.save(
        update_fields=(
            "status",
            "executed_at",
            "executed_by",
            "granted_count",
            "pending_claim_count",
            "updated_at",
        )
    )
    return batch, {"granted": granted_count, "pending_claim": pending_claim_count}


@transaction.atomic
def revoke_batch(*, batch_id: int, operator, reason: str) -> tuple[GrantBatch, dict]:
    reason = (reason or "").strip()
    if not reason:
        raise BatchValidationError("撤销原因不能为空。")
    if len(reason) > 255:
        raise BatchValidationError("撤销原因不能超过255个字符。")

    batch = GrantBatch.objects.select_for_update().get(pk=batch_id)
    if batch.status == GrantBatch.Status.REVOKED:
        return batch, {"revoked": 0}

    batch_grants = list(
        GrantBatchGrant.objects.select_related("course_grant").filter(batch_row__batch=batch)
    )
    revoked_count = 0
    for batch_grant in batch_grants:
        if batch_grant.course_grant.status not in (CourseGrant.Status.ACTIVE, CourseGrant.Status.PENDING):
            continue
        _, revoked = revoke_course_grant(
            grant_id=batch_grant.course_grant_id,
            reason=reason,
            operator=operator,
        )
        revoked_count += int(revoked)

    GrantBatchRow.objects.filter(
        batch=batch,
        batch_grants__isnull=False,
    ).exclude(status=GrantBatchRow.Status.REVOKED).update(status=GrantBatchRow.Status.REVOKED)
    batch.status = GrantBatch.Status.REVOKED
    batch.revoked_at = timezone.now()
    batch.revoked_by = operator
    batch.revoke_reason = reason
    batch.save(
        update_fields=("status", "revoked_at", "revoked_by", "revoke_reason", "updated_at")
    )
    return batch, {"revoked": revoked_count}
