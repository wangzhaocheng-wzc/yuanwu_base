"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { apiFetch } from "../lib/api";
import { clearSession, loadSession, refreshSession } from "../lib/session";
import { usePresentation } from "../presentation-provider";
import SiteHeader from "../site-header";

const copy = {
  zh: { eyebrow: "MY LEARNING", title: "继续你的 AI 实践", intro: "这里只显示服务端确认有效的课程权限。购买、批量开通或管理员赠送中的任一有效授权，都可以进入课程。", empty: "当前账号还没有已开通课程。", browse: "浏览课程", continue: "进入课程", permanent: "永久有效", source: "授权来源", sources: { website: "网站购买", free: "免费领取", live_batch: "直播/线下开通", admin: "管理员开通" } },
  en: { eyebrow: "MY LEARNING", title: "Continue your AI practice", intro: "Only server-confirmed course access appears here. Any valid purchase, batch activation, free claim or admin grant unlocks the course.", empty: "No courses are currently active for this account.", browse: "Browse courses", continue: "Open course", permanent: "Permanent access", source: "Access source", sources: { website: "Website purchase", free: "Free claim", live_batch: "Live/offline activation", admin: "Admin grant" } },
};

export default function LearningPage() {
  const { locale, copy: common } = usePresentation();
  const text = copy[locale];
  const [state, setState] = useState({ status: "loading", courses: [], error: "" });
  const loadCourses = useCallback(() => {
    const session = loadSession();
    if (!session) {
      setState({ status: "unauthenticated", courses: [], error: "" });
      return;
    }
    setState((current) => ({ ...current, status: "loading", error: "" }));
    const requestCourses = async () => {
      try {
        return await apiFetch("/learning/courses/", { token: session.access });
      } catch (error) {
        if (error.status !== 401) throw error;
        const renewed = await refreshSession();
        if (!renewed) throw error;
        return apiFetch("/learning/courses/", { token: renewed.access });
      }
    };
    requestCourses()
      .then((courses) => setState({ status: "ready", courses, error: "" }))
      .catch((error) => {
        if (error.status === 401) {
          clearSession();
          setState({ status: "unauthenticated", courses: [], error: "" });
        } else {
          setState({ status: "error", courses: [], error: error.message });
        }
      });
  }, []);
  useEffect(loadCourses, [loadCourses]);

  return <main><SiteHeader /><section className="page-hero shell compact"><p className="eyebrow">{text.eyebrow}</p><h1>{text.title}</h1><p>{text.intro}</p></section><section className="learning-list shell" aria-live="polite">
    {state.status === "loading" ? <div className="state-card"><span className="loader" />{common.loading}</div> : null}
    {state.status === "unauthenticated" ? <div className="state-card"><strong>{common.loginRequired}</strong><Link className="button" href="/login">{common.navLogin}</Link></div> : null}
    {state.status === "error" ? <div className="state-card error"><strong>{state.error}</strong><button className="ghost" type="button" onClick={loadCourses}>{common.retry}</button></div> : null}
    {state.status === "ready" && state.courses.length === 0 ? <div className="state-card"><strong>{text.empty}</strong><Link className="button" href="/courses">{text.browse}</Link></div> : null}
    {state.courses.map((course) => <article className="learning-card" key={course.id}><div className="learning-number">AI<span>COURSE</span></div><div><p className="eyebrow">WORKBUDDY × CODEX</p><h2>{course.title}</h2><p>{course.summary}</p><div className="grant-meta"><span>{text.source}: {course.grant_sources.map((source) => text.sources[source] || source).join(" · ")}</span><span>{course.valid_until ? new Date(course.valid_until).toLocaleDateString(locale === "en" ? "en-US" : "zh-CN") : text.permanent}</span></div></div><Link className="button" href={`/learning/courses/${course.slug}`}>{text.continue}</Link></article>)}
  </section></main>;
}
