"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { apiFetch } from "../../../lib/api";
import { clearSession, loadSession, refreshSession } from "../../../lib/session";
import { usePresentation } from "../../../presentation-provider";
import SiteHeader from "../../../site-header";

const copy = {
  zh: {
    eyebrow: "LEARNING SPACE",
    back: "我的学习",
    overview: "课程进度",
    complete: "已完成",
    lesson: "节课",
    ready: "开始学习",
    resume: "继续观看",
    rewatch: "再次观看",
    preview: "免费试看",
    pending: "视频待上传",
    processing: "视频处理中",
    unavailable: "暂不可播放",
    login: "登录后查看课程",
    noAccess: "该课程当前没有有效授权",
    noAccessNote: "若你已在线下购买，请联系课程运营人员核对开通信息。",
    browse: "浏览课程",
    loginNow: "去登录",
    minutes: "已观看",
  },
  en: {
    eyebrow: "LEARNING SPACE",
    back: "My learning",
    overview: "Course progress",
    complete: "complete",
    lesson: "lessons",
    ready: "Start learning",
    resume: "Resume",
    rewatch: "Watch again",
    preview: "Free preview",
    pending: "Video pending upload",
    processing: "Video processing",
    unavailable: "Unavailable",
    login: "Sign in to view this course",
    noAccess: "There is no active access for this course",
    noAccessNote: "If you purchased offline, please ask the course operator to verify your access.",
    browse: "Browse courses",
    loginNow: "Sign in",
    minutes: "watched",
  },
};

function secondsToDuration(seconds) {
  const minutes = Math.floor((seconds || 0) / 60);
  if (minutes < 60) return `${minutes} min`;
  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
}

export default function LearningCourseClient({ slug }) {
  const { locale, copy: common } = usePresentation();
  const text = copy[locale];
  const [state, setState] = useState({ status: "loading", course: null, error: "" });

  const loadCourse = useCallback(() => {
    const session = loadSession();
    if (!session?.access) {
      setState({ status: "unauthenticated", course: null, error: "" });
      return;
    }
    setState({ status: "loading", course: null, error: "" });
    const requestCourse = async () => {
      try {
        return await apiFetch(`/learning/courses/${slug}/`, { token: session.access });
      } catch (error) {
        if (error.status !== 401) throw error;
        const renewed = await refreshSession();
        if (!renewed) throw error;
        return apiFetch(`/learning/courses/${slug}/`, { token: renewed.access });
      }
    };
    requestCourse()
      .then((course) => setState({ status: "ready", course, error: "" }))
      .catch((error) => {
        if (error.status === 401) {
          clearSession();
          setState({ status: "unauthenticated", course: null, error: "" });
        } else if (error.status === 403) {
          setState({ status: "no-access", course: null, error: "" });
        } else {
          setState({ status: "error", course: null, error: error.message });
        }
      });
  }, [slug]);

  useEffect(loadCourse, [loadCourse]);

  const summary = useMemo(() => {
    const lessons = state.course?.lessons || [];
    const completed = lessons.filter((lesson) => lesson.progress.completed).length;
    const watched = lessons.reduce((total, lesson) => total + lesson.progress.watched_seconds, 0);
    return { completed, watched, total: lessons.length };
  }, [state.course]);

  return <main><SiteHeader /><section className="learning-course-shell shell">
    <Link className="back-link" href="/learning">← {text.back}</Link>
    {state.status === "loading" ? <div className="state-card"><span className="loader" />{common.loading}</div> : null}
    {state.status === "unauthenticated" ? <div className="state-card learning-empty"><strong>{text.login}</strong><Link className="button" href={`/login?next=${encodeURIComponent(`/learning/courses/${slug}`)}`}>{text.loginNow}</Link></div> : null}
    {state.status === "no-access" ? <div className="state-card learning-empty"><strong>{text.noAccess}</strong><span>{text.noAccessNote}</span><Link className="ghost" href="/courses">{text.browse}</Link></div> : null}
    {state.status === "error" ? <div className="state-card error"><strong>{state.error}</strong><button className="ghost" type="button" onClick={loadCourse}>{common.retry}</button></div> : null}
    {state.course ? <>
      <section className="learning-course-hero">
        <div><p className="eyebrow">{text.eyebrow}</p><h1>{state.course.title}</h1><p>{state.course.summary}</p></div>
        <aside className="course-progress-card" aria-label={text.overview}>
          <div className="course-progress-value"><strong>{summary.completed}</strong><span>/ {summary.total} {text.lesson}</span></div>
          <p>{text.complete}</p>
          <div className="course-progress-bar" aria-hidden="true"><i style={{ width: `${summary.total ? Math.round(summary.completed / summary.total * 100) : 0}%` }} /></div>
          <small>{text.minutes} {secondsToDuration(summary.watched)}</small>
        </aside>
      </section>
      <section className="lesson-list" aria-label={text.overview}>
        {state.course.lessons.map((lesson) => {
          const progress = lesson.progress;
          const playable = lesson.video_status === "ready";
          const action = progress.completed ? text.rewatch : progress.last_position_seconds > 0 ? text.resume : text.ready;
          const statusLabel = lesson.is_preview ? text.preview : lesson.video_status === "pending" ? text.pending : lesson.video_status === "processing" ? text.processing : playable ? action : text.unavailable;
          return <article className="lesson-row" key={lesson.id}>
            <div className={`lesson-order${progress.completed ? " is-complete" : ""}`}>{progress.completed ? "✓" : String(lesson.order).padStart(2, "0")}</div>
            <div className="lesson-copy"><p className="eyebrow">{lesson.is_preview ? text.preview : `LESSON ${String(lesson.order).padStart(2, "0")}`}</p><h2>{lesson.title}</h2><div className="lesson-meta"><span>{secondsToDuration(lesson.duration_seconds)}</span>{progress.watched_seconds > 0 ? <span>{text.minutes} {secondsToDuration(progress.watched_seconds)}</span> : null}</div>{!lesson.is_preview ? <div className="lesson-progress-bar"><i style={{ width: `${progress.completion_ratio}%` }} /></div> : null}</div>
            {playable ? <Link className="ghost lesson-action" href={`/watch/${lesson.id}?course=${encodeURIComponent(state.course.slug)}`}>{statusLabel}</Link> : <span className="lesson-status">{statusLabel}</span>}
          </article>;
        })}
      </section>
    </> : null}
  </section></main>;
}
