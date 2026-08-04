"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { apiFetch } from "../lib/api";
import { clearSession, loadSession, refreshSession } from "../lib/session";
import { ThemeLocaleControls, usePresentation } from "../presentation-provider";

const copy = {
  zh: {
    eyebrow: "OPERATIONS CONSOLE · INTERNAL",
    title: "课程运营工作台",
    intro: "按批次为线下或直播学员开通相同课程集合。预览只校验，确认执行后才会生成授权。",
    loginRequired: "请使用运营账号登录",
    noAccess: "当前账号没有运营后台访问权限。",
    login: "前往登录",
    overview: "开课批次",
    records: "批次记录",
    directory: "运营查询",
    manual: "单个授权",
    logout: "退出登录",
    step1: "01 / 配置批次",
    step2: "02 / 上传并预览",
    step3: "03 / 确认开课",
    batchName: "批次名称",
    batchNameHint: "例如：8 月直播回放补开",
    courses: "开通课程",
    validUntil: "统一到期日",
    permanent: "留空即永久有效",
    file: "学员名单（.xlsx）",
    fileHint: "列固定为：姓名、手机号、邮箱。手机号或邮箱至少填写一项。",
    download: "下载 Excel 模板",
    preview: "上传并生成预览",
    previewing: "正在校验…",
    execute: "确认执行开课",
    executing: "正在开课…",
    refresh: "刷新记录",
    results: "预览结果",
    resultIntro: "以下校验结果已经保存，但在点击“确认执行开课”前不会创建课程授权。",
    total: "总行数",
    valid: "可执行",
    invalid: "格式错误",
    conflict: "身份冲突",
    duplicate: "重复",
    granted: "直接开通",
    pending: "待认领",
    clearPreview: "新建批次",
    noBatches: "还没有创建过开课批次。",
    selectBatch: "从左侧选择一个批次查看详情。",
    sourceFile: "来源文件",
    effective: "有效期",
    created: "创建于",
    executeResult: "执行结果",
    learnerRows: "学员行",
    status: "状态",
    learner: "学员",
    identity: "身份",
    note: "说明",
    revokeTitle: "撤销本批次授权",
    revokeHint: "仅撤销本批次创建的有效或待认领授权，不影响购买、免费领取及其他批次的授权。",
    revokeReason: "撤销原因",
    revoke: "撤销批次",
    revoking: "正在撤销…",
    revokeConfirm: "确定撤销本批次所有可撤销授权吗？此操作不会影响其他来源授权。",
    search: "搜索邮箱、手机号、名称、课程或来源凭证",
    learners: "学员",
    grants: "授权",
    coursesTab: "课程",
    noData: "暂无记录。",
    allCourses: "课程目录",
    activeGrants: "有效授权",
    accessGrants: "授权记录",
    owner: "归属",
    source: "来源",
    expired: "到期",
    pendingNotice: "通知仅记录为待发送状态；本期不会自动发送短信或邮件。",
    manualEyebrow: "MANUAL COURSE GRANT",
    manualTitle: "为单个学员开通课程",
    manualIntro: "每次仅填写一个手机号或邮箱，可同时选择多门已发布课程。默认永久有效，也可设置统一到期日。",
    manualReadonly: "仅超级管理员可以创建或撤销单个授权；你可以查看现有记录。",
    identityType: "身份类型",
    email: "邮箱",
    phone: "手机号",
    identityValue: "邮箱或手机号",
    identityHint: "已验证身份会直接开通；未注册身份会生成 180 天待认领授权。",
    manualCourses: "选择要开通的课程",
    manualSubmit: "创建单个授权",
    manualSubmitting: "正在创建…",
    existingAccessTitle: "发现已有课程访问权限",
    existingAccessIntro: "以下课程已经拥有其他来源的有效授权。确认后会额外创建独立的管理员授权，不会覆盖或修改原授权。",
    existingAccessConfirm: "确认仍要新增管理员授权",
    existingAccessCancel: "返回修改",
    manualCreated: "单个课程授权已创建。",
    manualHistory: "单个授权记录",
    noManualGrants: "还没有管理员创建的单个授权。",
    searchManual: "搜索身份、课程或操作凭证",
    manualRevokeTitle: "撤销此管理员授权",
    manualRevokeHint: "仅撤销这一条管理员来源授权，不影响购买、免费领取或批量开课来源。",
    manualRevoke: "撤销授权",
    manualRevoking: "正在撤销…",
    manualRevoked: "管理员授权已撤销。",
    statuses: {
      previewed: "已预览", completed: "已完成", revoked: "已撤销", executing: "执行中", partially_failed: "部分失败",
      ready: "可执行", invalid: "格式错误", conflict: "身份冲突", duplicate: "文件重复", granted: "已开通", pending_claim: "待认领", failed: "执行失败",
      active: "有效", pending: "待认领", expired: "已过期",
    },
    sourceTypes: { website: "网站购买", free: "免费领取", live_batch: "批量开课", admin: "管理员赠送" },
  },
  en: {
    eyebrow: "OPERATIONS CONSOLE · INTERNAL",
    title: "Course Operations",
    intro: "Activate one shared course set for offline or live learners. Preview validates only; execution creates access grants.",
    loginRequired: "Sign in with an operations account",
    noAccess: "This account does not have access to Operations.",
    login: "Sign in",
    overview: "Activation batch",
    records: "Batch history",
    directory: "Operations lookup",
    manual: "Individual grant",
    logout: "Sign out",
    step1: "01 / Configure batch",
    step2: "02 / Upload and preview",
    step3: "03 / Confirm activation",
    batchName: "Batch name",
    batchNameHint: "Example: August live replay activation",
    courses: "Courses to activate",
    validUntil: "Shared expiry date",
    permanent: "Leave blank for permanent access",
    file: "Learner list (.xlsx)",
    fileHint: "Required columns: Name, Phone, Email. Phone or email is required for each learner.",
    download: "Download Excel template",
    preview: "Upload and create preview",
    previewing: "Validating…",
    execute: "Confirm activation",
    executing: "Activating…",
    refresh: "Refresh history",
    results: "Preview result",
    resultIntro: "These validation results are saved. No course grant exists until you confirm activation.",
    total: "Rows", valid: "Ready", invalid: "Invalid", conflict: "Conflict", duplicate: "Duplicate",
    granted: "Granted", pending: "Pending claim", clearPreview: "New batch", noBatches: "No activation batches yet.",
    selectBatch: "Select a batch on the left to view its details.", sourceFile: "Source file", effective: "Validity", created: "Created", executeResult: "Execution result", learnerRows: "Learner rows", status: "Status", learner: "Learner", identity: "Identity", note: "Note",
    revokeTitle: "Revoke this batch's grants", revokeHint: "Only grants created by this batch are revoked. Purchases, free claims and other batches are unaffected.", revokeReason: "Revocation reason", revoke: "Revoke batch", revoking: "Revoking…", revokeConfirm: "Revoke every revocable grant created by this batch? Grants from other sources stay active.",
    search: "Search email, phone, name, course or source reference", learners: "Learners", grants: "Grants", coursesTab: "Courses", noData: "No records.", allCourses: "Course catalog", activeGrants: "Active grants", accessGrants: "Access grants", owner: "Owner", source: "Source", expired: "Expiry", pendingNotice: "Notifications are recorded as pending only; no SMS or email is sent in this release.",
    manualEyebrow: "MANUAL COURSE GRANT",
    manualTitle: "Grant courses to one learner",
    manualIntro: "Enter exactly one phone number or email for each action, and select one or more published courses. Access is permanent unless a shared expiry date is set.",
    manualReadonly: "Only super-administrators can create or revoke individual grants. You may view existing records.",
    identityType: "Identity type",
    email: "Email",
    phone: "Phone",
    identityValue: "Email or phone",
    identityHint: "A verified identity receives access directly. An unregistered identity receives a 180-day pending claim.",
    manualCourses: "Courses to grant",
    manualSubmit: "Create individual grant",
    manualSubmitting: "Creating…",
    existingAccessTitle: "Existing course access found",
    existingAccessIntro: "These courses already have effective access from another source. Confirm to create a separate admin grant; the original grant will not be changed.",
    existingAccessConfirm: "Still add admin grant",
    existingAccessCancel: "Back to edit",
    manualCreated: "Individual course grant created.",
    manualHistory: "Individual grant records",
    noManualGrants: "No individually created admin grants yet.",
    searchManual: "Search identity, course or operation reference",
    manualRevokeTitle: "Revoke this admin grant",
    manualRevokeHint: "Only this admin-source grant is revoked. Purchases, free claims and batch access are unaffected.",
    manualRevoke: "Revoke grant",
    manualRevoking: "Revoking…",
    manualRevoked: "Admin grant revoked.",
    statuses: {
      previewed: "Previewed", completed: "Completed", revoked: "Revoked", executing: "Executing", partially_failed: "Partially failed",
      ready: "Ready", invalid: "Invalid", conflict: "Identity conflict", duplicate: "Duplicate", granted: "Granted", pending_claim: "Pending claim", failed: "Failed",
      active: "Active", pending: "Pending claim", expired: "Expired",
    },
    sourceTypes: { website: "Website purchase", free: "Free claim", live_batch: "Batch activation", admin: "Admin grant" },
  },
};

function dateText(value, locale, permanent) {
  if (!value) return permanent;
  return new Intl.DateTimeFormat(locale === "en" ? "en-US" : "zh-CN", {
    year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit",
  }).format(new Date(value));
}

function statusText(value, text) {
  return text.statuses[value] || value;
}

function statusClass(value) {
  if (["active", "completed", "granted", "ready"].includes(value)) return "is-good";
  if (["invalid", "conflict", "duplicate", "failed", "revoked"].includes(value)) return "is-risk";
  return "is-neutral";
}

function newOperationId() {
  if (typeof globalThis.crypto?.randomUUID === "function") return globalThis.crypto.randomUUID();
  return `manual-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

function SummaryGrid({ summary, text }) {
  const items = [
    ["total_rows", text.total], ["valid_rows", text.valid], ["invalid_rows", text.invalid],
    ["conflict_rows", text.conflict], ["duplicate_rows", text.duplicate],
  ];
  return <div className="ops-summary-grid">{items.map(([key, label]) => <div key={key}><strong>{summary?.[key] || 0}</strong><span>{label}</span></div>)}</div>;
}

export default function OperationsPage() {
  const { locale } = usePresentation();
  const text = copy[locale];
  const [access, setAccess] = useState({ status: "checking", me: null, error: "" });
  const [tab, setTab] = useState("overview");
  const [data, setData] = useState({ courses: [], batches: [], learners: [], grants: [], manualGrants: [] });
  const [detail, setDetail] = useState(null);
  const [form, setForm] = useState({ name: "", courseIds: [], validUntil: "", file: null });
  const [manualForm, setManualForm] = useState({ identityType: "email", identityValue: "", courseIds: [], validUntil: "", operationId: "" });
  const [manualExistingAccess, setManualExistingAccess] = useState([]);
  const [manualRevoke, setManualRevoke] = useState({ grantId: null, reason: "" });
  const [manualQuery, setManualQuery] = useState("");
  const [pending, setPending] = useState({ preview: false, execute: false, revoke: false, query: false, manualGrant: false, manualRevoke: false, manualQuery: false });
  const [message, setMessage] = useState({ error: "", success: "" });
  const [query, setQuery] = useState("");
  const [queryMode, setQueryMode] = useState("courses");
  const [revokeReason, setRevokeReason] = useState("");

  const request = useCallback(async (path, options = {}) => {
    const session = loadSession();
    if (!session) {
      const error = new Error("AUTH_REQUIRED");
      error.status = 401;
      throw error;
    }
    try {
      return await apiFetch(path, { ...options, token: session.access });
    } catch (error) {
      if (error.status !== 401) throw error;
      const renewed = await refreshSession();
      if (!renewed) throw error;
      return apiFetch(path, { ...options, token: renewed.access });
    }
  }, []);

  const loadHistory = useCallback(async () => {
    const [courses, batches, manualGrants] = await Promise.all([
      request("/ops/courses/"),
      request("/ops/grant-batches/"),
      request("/ops/manual-grants/"),
    ]);
    setData((current) => ({ ...current, courses, batches, manualGrants }));
  }, [request]);

  const loadDetail = useCallback(async (batchId) => {
    const result = await request(`/ops/grant-batches/${batchId}/`);
    setDetail(result);
    return result;
  }, [request]);

  useEffect(() => {
    request("/auth/me/")
      .then((me) => {
        if (!me.is_staff) {
          setAccess({ status: "denied", me, error: "" });
          return null;
        }
        setAccess({ status: "ready", me, error: "" });
        return loadHistory();
      })
      .catch((error) => {
        if (error.status === 401) clearSession();
        setAccess({ status: error.status === 401 ? "unauthenticated" : "error", me: null, error: error.message });
      });
  }, [loadHistory, request]);

  function updateForm(event) {
    const { name, value, files } = event.target;
    setForm((current) => ({ ...current, [name]: files ? files[0] || null : value }));
  }

  function toggleCourse(courseId) {
    setForm((current) => ({
      ...current,
      courseIds: current.courseIds.includes(courseId)
        ? current.courseIds.filter((id) => id !== courseId)
        : [...current.courseIds, courseId],
    }));
  }

  function updateManualForm(event) {
    const { name, value } = event.target;
    setManualExistingAccess([]);
    setManualForm((current) => ({ ...current, [name]: value }));
  }

  function toggleManualCourse(courseId) {
    setManualExistingAccess([]);
    setManualForm((current) => ({
      ...current,
      courseIds: current.courseIds.includes(courseId)
        ? current.courseIds.filter((id) => id !== courseId)
        : [...current.courseIds, courseId],
    }));
  }

  async function loadManualGrants(nextQuery = manualQuery) {
    setPending((current) => ({ ...current, manualQuery: true }));
    setMessage({ error: "", success: "" });
    try {
      const manualGrants = await request(`/ops/manual-grants/?q=${encodeURIComponent(nextQuery)}`);
      setData((current) => ({ ...current, manualGrants }));
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, manualQuery: false }));
    }
  }

  async function submitManualGrant(event, confirmExistingAccess = false) {
    event?.preventDefault();
    if (!manualForm.courseIds.length) return;
    const operationId = manualForm.operationId || newOperationId();
    if (!manualForm.operationId) setManualForm((current) => ({ ...current, operationId }));
    setPending((current) => ({ ...current, manualGrant: true }));
    setMessage({ error: "", success: "" });
    try {
      const result = await request("/ops/manual-grants/", {
        method: "POST",
        body: JSON.stringify({
          identity_type: manualForm.identityType,
          identity_value: manualForm.identityValue,
          course_ids: manualForm.courseIds,
          valid_until: manualForm.validUntil || null,
          operation_id: operationId,
          confirm_existing_access: confirmExistingAccess,
        }),
      });
      setManualExistingAccess([]);
      setManualForm({ identityType: "email", identityValue: "", courseIds: [], validUntil: "", operationId: "" });
      await loadHistory();
      if (manualQuery) await loadManualGrants(manualQuery);
      setMessage({ error: "", success: `${text.manualCreated} ${text.granted}: ${result.result.granted} · ${text.pending}: ${result.result.pending_claim}` });
    } catch (error) {
      if (error.status === 409 && error.payload?.code === "EXISTING_ACCESS_CONFIRMATION_REQUIRED") {
        setManualExistingAccess(error.payload.existing_access || []);
        return;
      }
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, manualGrant: false }));
    }
  }

  async function revokeManualGrant(grantId) {
    if (!manualRevoke.reason.trim()) return;
    setPending((current) => ({ ...current, manualRevoke: true }));
    setMessage({ error: "", success: "" });
    try {
      await request(`/ops/manual-grants/${grantId}/revoke/`, {
        method: "POST", body: JSON.stringify({ reason: manualRevoke.reason }),
      });
      setManualRevoke({ grantId: null, reason: "" });
      await loadHistory();
      if (manualQuery) await loadManualGrants(manualQuery);
      setMessage({ error: "", success: text.manualRevoked });
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, manualRevoke: false }));
    }
  }

  async function downloadTemplate() {
    setMessage({ error: "", success: "" });
    try {
      const file = await request("/ops/grant-batches/template/", { responseType: "blob" });
      const url = URL.createObjectURL(file);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "learner-import-template.xlsx";
      anchor.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    }
  }

  async function previewBatch(event) {
    event.preventDefault();
    if (!form.file) {
      setMessage({ error: locale === "en" ? "Choose an .xlsx learner list first." : "请先选择 .xlsx 学员名单。", success: "" });
      return;
    }
    setPending((current) => ({ ...current, preview: true }));
    setMessage({ error: "", success: "" });
    const body = new FormData();
    body.append("name", form.name);
    body.append("course_ids", JSON.stringify(form.courseIds));
    body.append("file", form.file);
    if (form.validUntil) body.append("valid_until", form.validUntil);
    try {
      const preview = await request("/ops/grant-batches/preview/", { method: "POST", body });
      await Promise.all([loadDetail(preview.id), loadHistory()]);
      setMessage({ error: "", success: locale === "en" ? "Preview saved. Review the rows before activation." : "预览已保存，请核对行级结果后再执行开课。" });
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, preview: false }));
    }
  }

  async function executeBatch() {
    if (!detail || detail.status !== "previewed") return;
    setPending((current) => ({ ...current, execute: true }));
    setMessage({ error: "", success: "" });
    try {
      await request(`/ops/grant-batches/${detail.id}/execute/`, { method: "POST", body: "{}" });
      await Promise.all([loadDetail(detail.id), loadHistory()]);
      setMessage({ error: "", success: locale === "en" ? "Batch activation completed." : "批次开课已完成。" });
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, execute: false }));
    }
  }

  async function revokeBatch() {
    if (!detail || !revokeReason.trim() || !window.confirm(text.revokeConfirm)) return;
    setPending((current) => ({ ...current, revoke: true }));
    setMessage({ error: "", success: "" });
    try {
      await request(`/ops/grant-batches/${detail.id}/revoke/`, {
        method: "POST", body: JSON.stringify({ reason: revokeReason }),
      });
      await Promise.all([loadDetail(detail.id), loadHistory()]);
      setMessage({ error: "", success: locale === "en" ? "Batch grants were revoked." : "本批次授权已撤销。" });
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, revoke: false }));
    }
  }

  async function loadQuery(nextMode = queryMode) {
    setPending((current) => ({ ...current, query: true }));
    setMessage({ error: "", success: "" });
    try {
      if (nextMode === "courses") {
        const courses = await request("/ops/courses/");
        setData((current) => ({ ...current, courses }));
      } else if (nextMode === "learners") {
        const learners = await request(`/ops/learners/?q=${encodeURIComponent(query)}`);
        setData((current) => ({ ...current, learners }));
      } else {
        const grants = await request(`/ops/grants/?q=${encodeURIComponent(query)}`);
        setData((current) => ({ ...current, grants }));
      }
    } catch (error) {
      setMessage({ error: error.message, success: "" });
    } finally {
      setPending((current) => ({ ...current, query: false }));
    }
  }

  function chooseQueryMode(mode) {
    setQueryMode(mode);
    loadQuery(mode);
  }

  if (access.status === "checking") return <main className="ops-guard"><div className="state-card"><span className="loader" />Loading…</div></main>;
  if (access.status === "unauthenticated") return <main className="ops-guard"><div className="state-card"><strong>{text.loginRequired}</strong><Link className="button" href="/login?next=%2Fops">{text.login}</Link></div></main>;
  if (access.status === "denied") return <main className="ops-guard"><div className="state-card error"><strong>{text.noAccess}</strong><Link className="ghost" href="/learning">{locale === "en" ? "Back to learning" : "返回我的学习"}</Link></div></main>;
  if (access.status === "error") return <main className="ops-guard"><div className="state-card error"><strong>{access.error}</strong></div></main>;

  return <main className="ops-shell">
    <header className="ops-header">
      <Link className="brand" href="/ops" aria-label={text.title}><span className="brand-mark">AI</span><span><strong>{text.title}</strong><small>{text.eyebrow}</small></span></Link>
      <div className="ops-header-actions"><span className="ops-user">{access.me.email}{access.me.is_superuser ? " · ROOT" : ""}</span><ThemeLocaleControls /><Link className="ghost ops-logout" href="/learning" onClick={clearSession}>{text.logout}</Link></div>
    </header>
    <div className="ops-layout">
      <aside className="ops-sidebar">
        <p className="eyebrow">INTERNAL / V1</p>
        <nav aria-label="Operations navigation">
          {[['overview', text.overview], ['manual', text.manual], ['records', text.records], ['directory', text.directory]].map(([key, label]) => <button key={key} type="button" className={tab === key ? "active" : ""} onClick={() => setTab(key)}>{label}<span>→</span></button>)}
        </nav>
        <div className="ops-side-note"><strong>{locale === "en" ? "Batch boundary" : "批次边界"}</strong><span>{text.revokeHint}</span></div>
      </aside>
      <section className="ops-content" aria-live="polite">
        {message.error ? <p className="ops-message error">{message.error}</p> : null}
        {message.success ? <p className="ops-message success">{message.success}</p> : null}
        {tab === "overview" ? <>
          <div className="ops-heading"><div><p className="eyebrow">{text.eyebrow}</p><h1>{text.title}</h1><p>{text.intro}</p></div></div>
          <div className="ops-workflow"><span>{text.step1}</span><i /><span>{text.step2}</span><i /><span>{text.step3}</span></div>
          <form className="ops-card ops-batch-form" onSubmit={previewBatch}>
            <div className="ops-form-field"><label htmlFor="batch-name">{text.batchName}</label><input id="batch-name" name="name" required maxLength={120} value={form.name} onChange={updateForm} placeholder={text.batchNameHint} /></div>
            <fieldset className="ops-course-picker"><legend>{text.courses}</legend><div>{data.courses.filter((course) => course.is_published).map((course) => <label key={course.id} className={form.courseIds.includes(course.id) ? "selected" : ""}><input type="checkbox" checked={form.courseIds.includes(course.id)} onChange={() => toggleCourse(course.id)} /><span>{course.title}</span><small>ONLINE</small></label>)}</div></fieldset>
            <div className="ops-form-grid"><div className="ops-form-field"><label htmlFor="valid-until">{text.validUntil}</label><input id="valid-until" name="validUntil" type="date" value={form.validUntil} onChange={updateForm} /><small>{text.permanent}</small></div><div className="ops-form-field"><label htmlFor="roster-file">{text.file}</label><input id="roster-file" name="file" type="file" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" onChange={updateForm} /><small>{text.fileHint}</small></div></div>
            <div className="ops-form-actions"><button type="button" className="text-button" onClick={downloadTemplate}>{text.download}</button><button className="button" disabled={pending.preview || !form.courseIds.length}>{pending.preview ? text.previewing : text.preview}</button></div>
          </form>
          {detail ? <section className="ops-detail-card"><div className="ops-section-title"><div><p className="eyebrow">{text.results}</p><h2>{detail.name}</h2><p>{text.resultIntro}</p></div><span className={`ops-status ${statusClass(detail.status)}`}>{statusText(detail.status, text)}</span></div><SummaryGrid summary={detail.summary} text={text} /><div className="ops-result-line"><span>{text.granted}: <b>{detail.result.granted}</b></span><span>{text.pending}: <b>{detail.result.pending_claim}</b></span></div>{detail.status === "previewed" ? <div className="ops-confirm-strip"><span>{text.pendingNotice}</span><button type="button" className="button" disabled={pending.execute || detail.summary.valid_rows === 0} onClick={executeBatch}>{pending.execute ? text.executing : text.execute}</button></div> : null}</section> : null}
        </> : null}
        {tab === "manual" ? <section className="ops-manual">
          <div className="ops-heading"><div><p className="eyebrow">{text.manualEyebrow}</p><h1>{text.manualTitle}</h1><p>{text.manualIntro}</p></div></div>
          {access.me.is_superuser ? <form className="ops-card ops-manual-form" onSubmit={submitManualGrant}>
            <div className="ops-form-grid">
              <div className="ops-form-field"><label htmlFor="manual-identity-type">{text.identityType}</label><select id="manual-identity-type" name="identityType" value={manualForm.identityType} onChange={updateManualForm}><option value="email">{text.email}</option><option value="phone">{text.phone}</option></select></div>
              <div className="ops-form-field"><label htmlFor="manual-identity-value">{text.identityValue}</label><input id="manual-identity-value" name="identityValue" required type={manualForm.identityType === "phone" ? "tel" : "email"} value={manualForm.identityValue} onChange={updateManualForm} placeholder={manualForm.identityType === "phone" ? "13800138000" : "learner@example.com"} /><small>{text.identityHint}</small></div>
            </div>
            <fieldset className="ops-course-picker"><legend>{text.manualCourses}</legend><div>{data.courses.filter((course) => course.is_published).map((course) => <label key={course.id} className={manualForm.courseIds.includes(course.id) ? "selected" : ""}><input type="checkbox" checked={manualForm.courseIds.includes(course.id)} onChange={() => toggleManualCourse(course.id)} /><span>{course.title}</span><small>ONLINE</small></label>)}</div></fieldset>
            <div className="ops-form-grid"><div className="ops-form-field"><label htmlFor="manual-valid-until">{text.validUntil}</label><input id="manual-valid-until" name="validUntil" type="date" value={manualForm.validUntil} onChange={updateManualForm} /><small>{text.permanent}</small></div></div>
            <div className="ops-form-actions"><span className="ops-inline-note">{text.pendingNotice}</span><button className="button" disabled={pending.manualGrant || !manualForm.courseIds.length}>{pending.manualGrant ? text.manualSubmitting : text.manualSubmit}</button></div>
            {manualExistingAccess.length ? <section className="ops-existing-access"><div><p className="eyebrow">CONFIRM REQUIRED</p><h2>{text.existingAccessTitle}</h2><p>{text.existingAccessIntro}</p></div><ul>{manualExistingAccess.map((item) => <li key={item.course.id}><strong>{item.course.title}</strong><span>{item.source_types.map((source) => text.sourceTypes[source] || source).join(" · ")}</span></li>)}</ul><div className="ops-form-actions"><button type="button" className="ghost" onClick={() => setManualExistingAccess([])}>{text.existingAccessCancel}</button><button type="button" className="button" disabled={pending.manualGrant} onClick={() => submitManualGrant(null, true)}>{pending.manualGrant ? text.manualSubmitting : text.existingAccessConfirm}</button></div></section> : null}
          </form> : <div className="ops-readonly-note"><strong>{text.manual}</strong><span>{text.manualReadonly}</span></div>}
          <section className="ops-manual-history"><div className="ops-heading compact"><div><p className="eyebrow">MANUAL GRANT LEDGER</p><h2>{text.manualHistory}</h2></div></div><form className="ops-search" onSubmit={(event) => { event.preventDefault(); loadManualGrants(); }}><input value={manualQuery} onChange={(event) => setManualQuery(event.target.value)} placeholder={text.searchManual} /><button className="button" disabled={pending.manualQuery}>{pending.manualQuery ? "…" : text.search}</button></form><div className="ops-query-list">{data.manualGrants.length ? data.manualGrants.map((grant) => <article key={grant.id} className="ops-manual-grant"><span className={`ops-status ${statusClass(grant.status)}`}>{statusText(grant.status, text)}</span><div><strong>{grant.course.title}</strong><small>{grant.owner.value} · {dateText(grant.valid_until, locale, text.permanent)}</small><small>{grant.source_reference}</small>{grant.revoked_reason ? <small>{text.revokeReason}: {grant.revoked_reason}</small> : null}</div><b>{text.sourceTypes[grant.source_type] || grant.source_type}</b>{access.me.is_superuser && grant.status !== "revoked" ? <div className="ops-manual-revoke"><label>{text.revokeReason}<input value={manualRevoke.grantId === grant.id ? manualRevoke.reason : ""} maxLength={255} onChange={(event) => setManualRevoke({ grantId: grant.id, reason: event.target.value })} /></label><button type="button" className="ops-danger-button" disabled={pending.manualRevoke || manualRevoke.grantId !== grant.id || !manualRevoke.reason.trim()} onClick={() => revokeManualGrant(grant.id)}>{pending.manualRevoke && manualRevoke.grantId === grant.id ? text.manualRevoking : text.manualRevoke}</button><small>{text.manualRevokeHint}</small></div> : null}</article>) : <div className="ops-empty">{text.noManualGrants}</div>}</div></section>
        </section> : null}
        {tab === "records" ? <section className="ops-records"><div className="ops-heading compact"><div><p className="eyebrow">BATCH HISTORY</p><h1>{text.records}</h1></div><button className="ghost" type="button" onClick={() => loadHistory().catch((error) => setMessage({ error: error.message, success: "" }))}>{text.refresh}</button></div><div className="ops-record-grid"><div className="ops-batch-list">{data.batches.length ? data.batches.map((batch) => <button key={batch.id} type="button" className={detail?.id === batch.id ? "selected" : ""} onClick={() => loadDetail(batch.id).catch((error) => setMessage({ error: error.message, success: "" }))}><span className={`ops-status ${statusClass(batch.status)}`}>{statusText(batch.status, text)}</span><strong>{batch.name}</strong><small>{batch.batch_no} · {dateText(batch.created_at, locale, text.permanent)}</small><span>{batch.courses.map((course) => course.title).join(" / ")}</span></button>) : <div className="ops-empty">{text.noBatches}</div>}</div><div className="ops-detail-panel">{detail ? <><div className="ops-section-title"><div><p className="eyebrow">{detail.batch_no}</p><h2>{detail.name}</h2></div><span className={`ops-status ${statusClass(detail.status)}`}>{statusText(detail.status, text)}</span></div><dl className="ops-definition-list"><div><dt>{text.sourceFile}</dt><dd>{detail.source_filename}</dd></div><div><dt>{text.effective}</dt><dd>{dateText(detail.valid_until, locale, text.permanent)}</dd></div><div><dt>{text.created}</dt><dd>{dateText(detail.created_at, locale, text.permanent)}</dd></div><div><dt>{text.executeResult}</dt><dd>{text.granted} {detail.result.granted} · {text.pending} {detail.result.pending_claim}</dd></div></dl><SummaryGrid summary={detail.summary} text={text} /><h3>{text.learnerRows}</h3><div className="ops-table-wrap"><table><thead><tr><th>#</th><th>{text.learner}</th><th>{text.identity}</th><th>{text.status}</th><th>{text.note}</th></tr></thead><tbody>{detail.rows.map((row) => <tr key={row.id}><td>{row.row_number}</td><td>{row.display_name || "—"}</td><td>{[row.phone, row.email].filter(Boolean).join(" / ")}</td><td><span className={`ops-status ${statusClass(row.status)}`}>{statusText(row.status, text)}</span></td><td>{row.error_message || row.matched_user || "—"}</td></tr>)}</tbody></table></div>{access.me.is_superuser && detail.status !== "revoked" ? <div className="ops-revoke-box"><div><h3>{text.revokeTitle}</h3><p>{text.revokeHint}</p></div><label>{text.revokeReason}<input value={revokeReason} maxLength={255} onChange={(event) => setRevokeReason(event.target.value)} /></label><button type="button" className="ops-danger-button" disabled={pending.revoke || !revokeReason.trim()} onClick={revokeBatch}>{pending.revoke ? text.revoking : text.revoke}</button></div> : null}</> : <div className="ops-empty">{text.selectBatch}</div>}</div></div></section> : null}
        {tab === "directory" ? <section className="ops-directory"><div className="ops-heading compact"><div><p className="eyebrow">LOOKUP</p><h1>{text.directory}</h1></div></div><div className="ops-query-tabs">{[['courses', text.coursesTab], ['learners', text.learners], ['grants', text.grants]].map(([key, label]) => <button key={key} type="button" className={queryMode === key ? "active" : ""} onClick={() => chooseQueryMode(key)}>{label}</button>)}</div>{queryMode !== "courses" ? <form className="ops-search" onSubmit={(event) => { event.preventDefault(); loadQuery(); }}><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={text.search} /><button className="button" disabled={pending.query}>{pending.query ? "…" : text.search}</button></form> : null}<div className="ops-query-list">{queryMode === "courses" ? data.courses.map((course) => <article key={course.id}><span className="ops-query-icon">AI</span><div><strong>{course.title}</strong><small>{course.slug} · {course.is_published ? "ONLINE" : "DRAFT"}</small></div><b>{course.grant_count} <small>{text.accessGrants}</small></b></article>) : null}{queryMode === "learners" ? (data.learners.length ? data.learners.map((learner) => <article key={learner.id}><span className="ops-query-icon">U</span><div><strong>{learner.display_name || learner.email}</strong><small>{[learner.email, learner.phone].filter(Boolean).join(" · ")}</small></div><b>{learner.active_grant_count} <small>{text.activeGrants}</small></b></article>) : <div className="ops-empty">{text.noData}</div>) : null}{queryMode === "grants" ? (data.grants.length ? data.grants.map((grant) => <article key={grant.id}><span className={`ops-status ${statusClass(grant.status)}`}>{statusText(grant.status, text)}</span><div><strong>{grant.course.title}</strong><small>{grant.owner.value} · {text.sourceTypes[grant.source_type] || grant.source_type}</small></div><b>{dateText(grant.valid_until, locale, text.permanent)}</b></article>) : <div className="ops-empty">{text.noData}</div>) : null}</div></section> : null}
      </section>
    </div>
  </main>;
}
