"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { apiFetch } from "../../lib/api";
import { clearSession, loadSession, refreshSession } from "../../lib/session";
import { usePresentation } from "../../presentation-provider";
import SiteHeader from "../../site-header";

const copy = {
  zh: { back: "返回课程", audience: "适合企业中非技术人员", open: "获得课程权限后立即开放全部章节", buy: "进入登录 / 注册", preview: "免费体验 20 分钟", unavailable: "视频待上传", curriculum: "课程目录", pending: "支付将在下一开发阶段接入；当前页面不会伪造购买成功。", lessons: "节", hours: "小时" },
  en: { back: "Back to courses", audience: "For non-technical enterprise teams", open: "All chapters open after access is granted", buy: "Sign in / Register", preview: "20-minute preview", unavailable: "Video pending upload", curriculum: "Curriculum", pending: "Payment will be connected in the next phase. This page never simulates a successful purchase.", lessons: "lessons", hours: "hours" },
};

export default function CourseDetailClient({ slug }) {
  const { locale, copy: common } = usePresentation();
  const text = copy[locale];
  const [state, setState] = useState({ status: "loading", course: null, error: "" });
  const loadCourse = useCallback(() => {
    setState({ status: "loading", course: null, error: "" });
    const session = loadSession();
    const requestCourse = async () => {
      try {
        return await apiFetch(`/courses/${slug}/`, { token: session?.access });
      } catch (error) {
        if (session && error.status === 401) {
          const renewed = await refreshSession();
          if (renewed) return apiFetch(`/courses/${slug}/`, { token: renewed.access });
          clearSession();
          return apiFetch(`/courses/${slug}/`);
        }
        throw error;
      }
    };
    requestCourse().then((course) => setState({ status: "ready", course, error: "" })).catch((error) => setState({ status: "error", course: null, error: error.message }));
  }, [slug]);
  useEffect(loadCourse, [loadCourse]);

  return <main><SiteHeader /><section className="detail-shell shell">
    <Link className="back-link" href="/courses">← {text.back}</Link>
    {state.status === "loading" ? <div className="state-card"><span className="loader" />{common.loading}</div> : null}
    {state.status === "error" ? <div className="state-card error"><strong>{state.error}</strong><button className="ghost" type="button" onClick={loadCourse}>{common.retry}</button></div> : null}
    {state.course ? <><div className="course-detail-grid"><div><p className="eyebrow">WORKBUDDY × CODEX</p><h1>{state.course.title}</h1><p className="intro">{state.course.summary}</p><div className="detail-points"><span>{text.audience}</span><span>{state.course.lessons.length} {text.lessons} · {Math.round(state.course.estimated_duration_minutes / 60)} {text.hours}</span><span>{text.open}</span></div></div><aside className="purchase-card"><span className="badge">{state.course.is_free ? "FREE" : "FLAGSHIP PROGRAM"}</span><strong className="price">{state.course.is_free ? "¥0" : `¥${(state.course.price_fen / 100).toFixed(0)}`}</strong><Link className="button wide" href="/login">{text.buy}</Link><button className="ghost wide" type="button" disabled>{text.preview} · {text.unavailable}</button><small>{text.pending}</small></aside></div><section className="curriculum"><p className="eyebrow">08 / MODULES</p><h2>{text.curriculum}</h2><ol>{state.course.lessons.map((lesson) => <li key={lesson.id}><span>{String(lesson.order).padStart(2, "0")}</span><div><strong>{lesson.title}</strong><small>{lesson.is_preview ? text.preview : text.unavailable}</small></div></li>)}</ol></section></> : null}
  </section></main>;
}
