"use client";

import Link from "next/link";
import { Suspense, useCallback, useEffect, useRef, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { apiFetch } from "../../lib/api";
import { buildFreeClaimLoginPath, claimFreeCourse } from "../../lib/free-course-claim";
import { clearSession, loadSession, refreshSession } from "../../lib/session";
import { usePresentation } from "../../presentation-provider";
import SiteHeader from "../../site-header";

const copy = {
  zh: { back: "返回课程", audience: "适合企业中非技术人员", open: "获得课程权限后立即开放全部章节", buy: "进入登录 / 注册", claim: "立即领取", claiming: "正在开通…", claimNote: "登录后即可直接开通课程", preview: "免费体验 20 分钟", unavailable: "视频待上传", curriculum: "课程目录", pending: "个人购课支付即将开放；当前页面不会伪造购买成功。", lessons: "节", hours: "小时" },
  en: { back: "Back to courses", audience: "For non-technical enterprise teams", open: "All chapters open after access is granted", buy: "Sign in / Register", claim: "Claim course", claiming: "Opening access…", claimNote: "Sign in to open this course immediately", preview: "20-minute preview", unavailable: "Video pending upload", curriculum: "Curriculum", pending: "Personal course payments will be available later. This page never simulates a successful purchase.", lessons: "lessons", hours: "hours" },
};

export default function CourseDetailClient({ slug }) {
  return <Suspense fallback={<main><SiteHeader /><section className="detail-shell shell"><div className="state-card"><span className="loader" />Loading…</div></section></main>}><CourseDetailContent slug={slug} /></Suspense>;
}

function CourseDetailContent({ slug }) {
  const { locale, copy: common } = usePresentation();
  const text = copy[locale];
  const router = useRouter();
  const searchParams = useSearchParams();
  const automaticClaimRef = useRef(false);
  const [state, setState] = useState({ status: "loading", course: null, error: "" });
  const [claimState, setClaimState] = useState({ status: "idle", error: "" });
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

  const claimCourse = useCallback(async () => {
    const session = loadSession();
    if (!session?.access) {
      router.push(buildFreeClaimLoginPath(slug));
      return;
    }
    setClaimState({ status: "claiming", error: "" });
    try {
      let result;
      try {
        result = await claimFreeCourse({ slug, token: session.access });
      } catch (error) {
        if (error.status !== 401) throw error;
        const renewed = await refreshSession();
        if (!renewed) {
          clearSession();
          router.push(buildFreeClaimLoginPath(slug));
          return;
        }
        result = await claimFreeCourse({ slug, token: renewed.access });
      }
      setClaimState({ status: result.already_claimed ? "claimed" : "opened", error: "" });
      router.replace("/learning");
    } catch (error) {
      setClaimState({ status: "error", error: error.message });
    }
  }, [router, slug]);

  useEffect(() => {
    if (searchParams.get("claim") !== "1" || !state.course?.is_free || automaticClaimRef.current) return;
    automaticClaimRef.current = true;
    claimCourse();
  }, [claimCourse, searchParams, state.course?.is_free]);

  const previewLesson = state.course?.lessons.find((lesson) => lesson.is_preview);

  return <main><SiteHeader /><section className="detail-shell shell">
    <Link className="back-link" href="/courses">← {text.back}</Link>
    {state.status === "loading" ? <div className="state-card"><span className="loader" />{common.loading}</div> : null}
    {state.status === "error" ? <div className="state-card error"><strong>{state.error}</strong><button className="ghost" type="button" onClick={loadCourse}>{common.retry}</button></div> : null}
    {state.course ? <><div className="course-detail-grid"><div><p className="eyebrow">WORKBUDDY × CODEX</p><h1>{state.course.title}</h1><p className="intro">{state.course.summary}</p><div className="detail-points"><span>{text.audience}</span><span>{state.course.lessons.length} {text.lessons} · {Math.round(state.course.estimated_duration_minutes / 60)} {text.hours}</span><span>{text.open}</span></div></div><aside className="purchase-card"><span className="badge">{state.course.is_free ? "FREE" : "FLAGSHIP PROGRAM"}</span><strong className="price">{state.course.is_free ? "¥0" : `¥${(state.course.price_fen / 100).toFixed(0)}`}</strong>{state.course.is_free ? <><button className="button wide" type="button" onClick={claimCourse} disabled={claimState.status === "claiming"}>{claimState.status === "claiming" ? text.claiming : text.claim}</button><small className={claimState.status === "error" ? "form-message error" : ""}>{claimState.error || text.claimNote}</small></> : <><Link className="button wide" href="/login">{text.buy}</Link><small>{text.pending}</small></>}{previewLesson ? <Link className="ghost wide" href={`/watch/${previewLesson.id}`}>{text.preview}</Link> : <button className="ghost wide" type="button" disabled>{text.preview} · {text.unavailable}</button>}</aside></div><section className="curriculum"><p className="eyebrow">08 / MODULES</p><h2>{text.curriculum}</h2><ol>{state.course.lessons.map((lesson) => <li key={lesson.id}><span>{String(lesson.order).padStart(2, "0")}</span><div><strong>{lesson.title}</strong><small>{lesson.is_preview ? text.preview : text.unavailable}</small></div></li>)}</ol></section></> : null}
  </section></main>;
}
