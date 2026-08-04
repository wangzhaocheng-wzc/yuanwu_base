"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const HEARTBEAT_SECONDS = 15;

function asSecond(value) {
  return Math.max(0, Math.floor(Number(value) || 0));
}

export default function VideoPlayer({ streamUrl, subtitles, watermark, initialPosition, trackProgress, onReportProgress, labels }) {
  const videoRef = useRef(null);
  const initialPositionRef = useRef(asSecond(initialPosition));
  const restoredRef = useRef(false);
  const activeStartRef = useRef(null);
  const lastKnownPositionRef = useRef(0);
  const lastHeartbeatRef = useRef(0);
  const reportQueueRef = useRef(Promise.resolve());
  const flushRef = useRef(null);
  const [playerError, setPlayerError] = useState("");

  const queueProgress = useCallback(({ end, nextStart, position, keepalive = false }) => {
    if (!trackProgress || !onReportProgress) return Promise.resolve();
    const safeEnd = asSecond(end);
    const safePosition = asSecond(position);
    const start = activeStartRef.current;
    activeStartRef.current = nextStart === null ? null : asSecond(nextStart);
    if (start === null || safeEnd <= start) return Promise.resolve();
    const payload = { ranges: [{ start, end: safeEnd }], position_seconds: safePosition, keepalive };
    reportQueueRef.current = reportQueueRef.current
      .catch(() => undefined)
      .then(() => onReportProgress(payload))
      .catch(() => setPlayerError(labels.progressError));
    return reportQueueRef.current;
  }, [labels.progressError, onReportProgress, trackProgress]);

  const flushAtCurrentPosition = useCallback((keepalive = false) => {
    const video = videoRef.current;
    if (!video) return Promise.resolve();
    const position = asSecond(video.currentTime);
    return queueProgress({ end: position, nextStart: null, position, keepalive });
  }, [queueProgress]);

  useEffect(() => {
    flushRef.current = flushAtCurrentPosition;
  }, [flushAtCurrentPosition]);

  useEffect(() => {
    const reportBeforeUnload = () => {
      flushRef.current?.(true);
    };
    window.addEventListener("pagehide", reportBeforeUnload);
    return () => {
      window.removeEventListener("pagehide", reportBeforeUnload);
      reportBeforeUnload();
    };
  }, []);

  useEffect(() => {
    const video = videoRef.current;
    if (!video || !streamUrl) return undefined;
    let hls;
    let cancelled = false;
    restoredRef.current = false;
    setPlayerError("");

    const attachStream = async () => {
      if (video.canPlayType("application/vnd.apple.mpegurl")) {
        video.src = streamUrl;
        return;
      }
      try {
        const module = await import("hls.js");
        if (cancelled) return;
        const Hls = module.default;
        if (!Hls.isSupported()) {
          setPlayerError(labels.unsupported);
          return;
        }
        hls = new Hls({ enableWorker: true });
        hls.loadSource(streamUrl);
        hls.attachMedia(video);
        hls.on(Hls.Events.ERROR, (_, data) => {
          if (!data.fatal) return;
          if (data.type === Hls.ErrorTypes.NETWORK_ERROR) {
            hls.startLoad();
          } else if (data.type === Hls.ErrorTypes.MEDIA_ERROR) {
            hls.recoverMediaError();
          } else {
            setPlayerError(labels.loadError);
            hls.destroy();
          }
        });
      } catch {
        setPlayerError(labels.loadError);
      }
    };
    attachStream();
    return () => {
      cancelled = true;
      hls?.destroy();
      video.removeAttribute("src");
      video.load();
    };
  }, [labels.loadError, labels.unsupported, streamUrl]);

  const handleLoadedMetadata = useCallback((event) => {
    const video = event.currentTarget;
    if (restoredRef.current || initialPositionRef.current <= 0) return;
    video.currentTime = Math.min(initialPositionRef.current, Math.max(0, video.duration - 1));
    lastKnownPositionRef.current = asSecond(video.currentTime);
    restoredRef.current = true;
  }, []);

  const handlePlaying = useCallback((event) => {
    const position = asSecond(event.currentTarget.currentTime);
    activeStartRef.current = position;
    lastKnownPositionRef.current = position;
    lastHeartbeatRef.current = position;
  }, []);

  const handleTimeUpdate = useCallback((event) => {
    const position = asSecond(event.currentTarget.currentTime);
    lastKnownPositionRef.current = position;
    if (activeStartRef.current !== null && position - lastHeartbeatRef.current >= HEARTBEAT_SECONDS) {
      lastHeartbeatRef.current = position;
      queueProgress({ end: position, nextStart: position, position });
    }
  }, [queueProgress]);

  const handleSeeking = useCallback((event) => {
    const previousPosition = lastKnownPositionRef.current;
    const nextPosition = asSecond(event.currentTarget.currentTime);
    queueProgress({ end: previousPosition, nextStart: null, position: nextPosition });
  }, [queueProgress]);

  const handleSeeked = useCallback((event) => {
    const video = event.currentTarget;
    const position = asSecond(video.currentTime);
    lastKnownPositionRef.current = position;
    lastHeartbeatRef.current = position;
    if (!video.paused) activeStartRef.current = position;
  }, []);

  const handlePause = useCallback((event) => {
    const position = asSecond(event.currentTarget.currentTime);
    lastKnownPositionRef.current = position;
    queueProgress({ end: position, nextStart: null, position });
  }, [queueProgress]);

  const handleEnded = useCallback((event) => {
    const position = asSecond(event.currentTarget.currentTime);
    lastKnownPositionRef.current = position;
    queueProgress({ end: position, nextStart: null, position });
  }, [queueProgress]);

  return <div className="video-player-frame">
    <video
      ref={videoRef}
      className="video-player"
      controls
      playsInline
      preload="metadata"
      onLoadedMetadata={handleLoadedMetadata}
      onPlaying={handlePlaying}
      onTimeUpdate={handleTimeUpdate}
      onSeeking={handleSeeking}
      onSeeked={handleSeeked}
      onPause={handlePause}
      onEnded={handleEnded}
    >
      {subtitles.map((track, index) => <track key={`${track.language}-${track.format}`} kind="subtitles" src={track.url} srcLang={track.language} label={track.language} default={index === 0} />)}
    </video>
    {watermark?.label ? <div className="video-watermark" aria-hidden="true"><span>{watermark.label}</span></div> : null}
    {playerError ? <p className="video-player-message">{playerError}</p> : null}
  </div>;
}
