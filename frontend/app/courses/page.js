"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { apiFetch } from "../lib/api";
import { usePresentation } from "../presentation-provider";
import SiteHeader from "../site-header";

const copy = {
  zh: { eyebrow: "COURSE CATALOG", title: "把 AI 技能，练成真实工作的能力", intro: "课程购买后立即开放全部已发布课时。已有直播或线下学员，可在运营开通后直接进入学习中心。", empty: "课程正在准备中，请稍后再来。", lessons: "节课", hours: "小时", view: "查看课程", paid: "付费课程", free: "免费课程" },
  en: { eyebrow: "COURSE CATALOG", title: "Turn AI skills into practical capability", intro: "All published lessons open immediately after access is granted. Existing live learners can enter the learning center directly after activation.", empty: "Courses are being prepared. Please check back soon.", lessons: "lessons", hours: "hours", view: "View course", paid: "Paid", free: "Free" },
};

export default function CoursesPage() {
  const { locale, copy: common } = usePresentation();
  const text = copy[locale];
  const [state, setState] = useState({ status: "loading", courses: [], error: "" });
  const loadCourses = useCallback(() => {
    setState((current) => ({ ...current, status: "loading", error: "" }));
    apiFetch("/courses/")
      .then((courses) => setState({ status: "ready", courses, error: "" }))
      .catch((error) => setState({ status: "error", courses: [], error: error.message }));
  }, []);
  useEffect(loadCourses, [loadCourses]);

  return <main><SiteHeader /><section className="page-hero shell"><p className="eyebrow">{text.eyebrow}</p><h1>{text.title}</h1><p>{text.intro}</p></section><section className="catalog shell" aria-live="polite">
    {state.status === "loading" ? <div className="state-card"><span className="loader" />{common.loading}</div> : null}
    {state.status === "error" ? <div className="state-card error"><strong>{state.error}</strong><button className="ghost" type="button" onClick={loadCourses}>{common.retry}</button></div> : null}
    {state.status === "ready" && state.courses.length === 0 ? <div className="state-card">{text.empty}</div> : null}
    <div className="course-grid">{state.courses.map((course) => <article className="course-card" key={course.id}><div className="course-visual"><span>WORKBUDDY × CODEX</span><b>AI<br />PRACTICE</b></div><div className="course-body"><span className="badge">{course.is_free ? text.free : text.paid}</span><h2>{course.title}</h2><p>{course.summary}</p><div className="course-meta"><span>{course.lessons.length} {text.lessons}</span><span>{Math.round(course.estimated_duration_minutes / 60)} {text.hours}</span><strong>{course.is_free ? "¥0" : `¥${(course.price_fen / 100).toFixed(0)}`}</strong></div><Link className="button" href={`/courses/${course.slug}`}>{text.view}</Link></div></article>)}</div>
  </section></main>;
}

