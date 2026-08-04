"use client";

import { useCallback, useEffect, useState } from "react";
import { apiFetch } from "../../lib/api";
import { clearSession, loadSession, refreshSession } from "../../lib/session";
import { usePresentation } from "../../presentation-provider";

const copy = {
  zh: {
    eyebrow: "PERSONAL PRACTICE",
    title: "这一节，你想完成什么？",
    note: "仅自己可见，不影响课程完成状态。",
    goal: "写一个简短实践目标",
    todo: "待办事项",
    add: "添加待办",
    save: "保存我的清单",
    saving: "正在保存…",
    saved: "已保存",
    remove: "删除",
  },
  en: {
    eyebrow: "PERSONAL PRACTICE",
    title: "What would you like to complete?",
    note: "Only visible to you. It does not affect course completion.",
    goal: "Write a short practice goal",
    todo: "Checklist",
    add: "Add item",
    save: "Save my list",
    saving: "Saving…",
    saved: "Saved",
    remove: "Remove",
  },
};

function blankItem() {
  return { id: `new-${Date.now()}-${Math.random().toString(36).slice(2)}`, content: "", completed: false };
}

export default function PracticePlan({ lessonId }) {
  const { locale } = usePresentation();
  const text = copy[locale];
  const [state, setState] = useState({ status: "loading", goal: "", items: [], message: "" });

  const request = useCallback(async (path, options = {}) => {
    const session = loadSession();
    if (!session?.access) throw new Error("AUTH_REQUIRED");
    try {
      return await apiFetch(path, { ...options, token: session.access });
    } catch (error) {
      if (error.status !== 401) throw error;
      const renewed = await refreshSession();
      if (!renewed) {
        clearSession();
        throw error;
      }
      return apiFetch(path, { ...options, token: renewed.access });
    }
  }, []);

  const loadPlan = useCallback(() => {
    setState((current) => ({ ...current, status: "loading", message: "" }));
    request(`/learning/lessons/${lessonId}/practice/`)
      .then((plan) => setState({ status: "ready", goal: plan.goal, items: plan.items, message: "" }))
      .catch((error) => setState((current) => ({ ...current, status: "error", message: error.message })));
  }, [lessonId, request]);

  useEffect(loadPlan, [loadPlan]);

  const updateItem = (id, patch) => setState((current) => ({
    ...current,
    message: "",
    items: current.items.map((item) => item.id === id ? { ...item, ...patch } : item),
  }));

  const savePlan = async () => {
    const items = state.items.filter((item) => item.content.trim());
    setState((current) => ({ ...current, status: "saving", message: "" }));
    try {
      const plan = await request(`/learning/lessons/${lessonId}/practice/`, {
        method: "PUT",
        body: JSON.stringify({ goal: state.goal.trim(), items }),
      });
      setState({ status: "ready", goal: plan.goal, items: plan.items, message: text.saved });
    } catch (error) {
      setState((current) => ({ ...current, status: "ready", message: error.message }));
    }
  };

  return <section className="practice-card">
    <p className="eyebrow">{text.eyebrow}</p><h2>{text.title}</h2><p>{text.note}</p>
    {state.status === "loading" ? <div className="practice-loading"><span className="loader" /></div> : <>
      <label className="practice-goal"><span>{text.goal}</span><input value={state.goal} maxLength="200" onChange={(event) => setState((current) => ({ ...current, goal: event.target.value, message: "" }))} /></label>
      <div className="practice-items"><span>{text.todo}</span>{state.items.map((item) => <div className="practice-item" key={item.id}><input aria-label={text.todo} type="checkbox" checked={item.completed} onChange={(event) => updateItem(item.id, { completed: event.target.checked })} /><input aria-label={text.todo} value={item.content} maxLength="280" onChange={(event) => updateItem(item.id, { content: event.target.value })} /><button type="button" onClick={() => setState((current) => ({ ...current, items: current.items.filter((entry) => entry.id !== item.id), message: "" }))}>{text.remove}</button></div>)}</div>
      {state.items.length < 20 ? <button className="text-button" type="button" onClick={() => setState((current) => ({ ...current, items: [...current.items, blankItem()], message: "" }))}>＋ {text.add}</button> : null}
      <div className="practice-actions"><button className="button" type="button" onClick={savePlan} disabled={state.status === "saving"}>{state.status === "saving" ? text.saving : text.save}</button>{state.message ? <small className={state.status === "error" ? "form-message error" : ""}>{state.message}</small> : null}</div>
    </>}
  </section>;
}
