"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { apiFetch } from "../../lib/api";
import { clearSession, loadSession, refreshSession } from "../../lib/session";
import { usePresentation } from "../../presentation-provider";
import SiteHeader from "../../site-header";
import PracticePlan from "./practice-plan";
import VideoPlayer from "./video-player";

const copy = {
  zh: {
    back: "返回课程",
    lesson: "课程回放",
    preview: "免费试看",
    granted: "已开通课程",
    resume: "将从上次观看位置继续",
    pendingTitle: "视频待上传",
    pendingNote: "课程运营人员上传并完成转码后，视频会自动在这里开放。",
    forbiddenTitle: "需要课程权限",
    forbiddenNote: "请登录已开通课程的账号后观看正式课时。",
    login: "登录后观看",
    browse: "浏览课程",
    loadError: "暂时无法加载播放信息，请稍后重试。",
    retry: "重新加载",
    unsupported: "当前浏览器不支持此视频格式。",
    playerLoadError: "视频流加载失败，请刷新后重试。",
    progressError: "观看进度将在下次播放时继续同步。",
    subtitles: "字幕可用",
  },
  en: {
    back: "Back to course",
    lesson: "COURSE REPLAY",
    preview: "Free preview",
    granted: "Course access active",
    resume: "You will continue from your last position",
    pendingTitle: "Video pending upload",
    pendingNote: "This lesson will open here automatically after the course operator uploads and processes the video.",
    forbiddenTitle: "Course access required",
    forbiddenNote: "Sign in with an account that has access to watch a full lesson.",
    login: "Sign in to watch",
    browse: "Browse courses",
    loadError: "Playback information is unavailable. Please try again shortly.",
    retry: "Try again",
    unsupported: "This browser does not support the video format.",
    playerLoadError: "The video stream failed to load. Refresh and try again.",
    progressError: "Watching progress will sync again when playback resumes.",
    subtitles: "Subtitles available",
  },
};

function secondsToTime(seconds) {
  const value = Math.max(0, Math.floor(seconds || 0));
  const hours = Math.floor(value / 3600);
  const minutes = Math.floor(value % 3600 / 60);
  const remaining = value % 60;
  return hours ? `${hours}:${String(minutes).padStart(2, "0")}:${String(remaining).padStart(2, "0")}` : `${minutes}:${String(remaining).padStart(2, "0")}`;
}

export default function WatchLessonClient({ lessonId }) {
  const { locale, copy: common } = usePresentation();
  const text = copy[locale];
  const searchParams = useSearchParams();
  const courseSlug = searchParams.get("course");
  const [state, setState] = useState({ status: "loading", playback: null, error: "" });

  const loadPlayback = useCallback(() => {
    setState({ status: "loading", playback: null, error: "" });
    const requestPlayback = async () => {
      const session = loadSession();
      try {
        return await apiFetch(`/learning/lessons/${lessonId}/playback/`, { token: session?.access });
      } catch (error) {
        if (error.status !== 401 || !session) throw error;
        const renewed = await refreshSession();
        if (renewed) return apiFetch(`/learning/lessons/${lessonId}/playback/`, { token: renewed.access });
        clearSession();
        return apiFetch(`/learning/lessons/${lessonId}/playback/`);
      }
    };
    requestPlayback()
      .then((playback) => setState({ status: "ready", playback, error: "" }))
      .catch((error) => {
        if (error.status === 403) {
          setState({ status: "forbidden", playback: null, error: "" });
        } else if (error.status === 409) {
          setState({ status: "pending", playback: null, error: "" });
        } else {
          setState({ status: "error", playback: null, error: error.message || text.loadError });
        }
      });
  }, [lessonId, text.loadError]);

  useEffect(loadPlayback, [loadPlayback]);

  const reportProgress = useCallback(async ({ ranges, position_seconds, keepalive }) => {
    const session = loadSession();
    if (!session?.access) return;
    const options = {
      method: "PUT",
      body: JSON.stringify({ ranges, position_seconds }),
      keepalive,
    };
    let progress;
    try {
      progress = await apiFetch(`/learning/lessons/${lessonId}/progress/`, { ...options, token: session.access });
    } catch (error) {
      if (error.status !== 401) throw error;
      const renewed = await refreshSession();
      if (!renewed) {
        clearSession();
        throw error;
      }
      progress = await apiFetch(`/learning/lessons/${lessonId}/progress/`, { ...options, token: renewed.access });
    }
    setState((current) => current.playback ? { ...current, playback: { ...current.playback, progress } } : current);
  }, [lessonId]);

  const nextPath = useMemo(() => `/watch/${lessonId}${courseSlug ? `?course=${encodeURIComponent(courseSlug)}` : ""}`, [courseSlug, lessonId]);
  const backPath = courseSlug ? `/learning/courses/${courseSlug}` : "/learning";
  const playerLabels = useMemo(() => ({ unsupported: text.unsupported, loadError: text.playerLoadError, progressError: text.progressError }), [text]);

  return <main><SiteHeader /><section className="watch-shell shell">
    <Link className="back-link" href={backPath}>← {text.back}</Link>
    {state.status === "loading" ? <div className="state-card"><span className="loader" />{common.loading}</div> : null}
    {state.status === "pending" ? <div className="state-card video-state"><strong>{text.pendingTitle}</strong><span>{text.pendingNote}</span><Link className="ghost" href={backPath}>{text.back}</Link></div> : null}
    {state.status === "forbidden" ? <div className="state-card video-state"><strong>{text.forbiddenTitle}</strong><span>{text.forbiddenNote}</span><div><Link className="button" href={`/login?next=${encodeURIComponent(nextPath)}`}>{text.login}</Link><Link className="ghost" href="/courses">{text.browse}</Link></div></div> : null}
    {state.status === "error" ? <div className="state-card video-state error"><strong>{state.error || text.loadError}</strong><button className="ghost" type="button" onClick={loadPlayback}>{text.retry}</button></div> : null}
    {state.playback ? <>
      <div className="watch-heading"><div><p className="eyebrow">{text.lesson}</p><h1>{state.playback.lesson.title}</h1><p>{state.playback.access === "preview" ? text.preview : text.granted}</p></div><div className="watch-meta"><span>{secondsToTime(state.playback.lesson.duration_seconds)}</span>{state.playback.subtitles.length ? <span>{text.subtitles}</span> : null}</div></div>
      <VideoPlayer streamUrl={state.playback.stream.url} subtitles={state.playback.subtitles} watermark={state.playback.watermark} initialPosition={state.playback.progress?.last_position_seconds} trackProgress={state.playback.access === "granted"} onReportProgress={reportProgress} labels={playerLabels} />
      {state.playback.access === "granted" && state.playback.progress?.last_position_seconds > 0 ? <p className="resume-hint">{text.resume} · {secondsToTime(state.playback.progress.last_position_seconds)}</p> : null}
      {state.playback.access === "granted" ? <PracticePlan lessonId={lessonId} /> : null}
    </> : null}
  </section></main>;
}
