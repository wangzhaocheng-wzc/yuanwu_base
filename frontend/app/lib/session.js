const SESSION_KEY = "yuanwu.auth:v1";

import { apiFetch } from "./api.js";

export function loadSession() {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.sessionStorage.getItem(SESSION_KEY);
    if (!raw) return null;
    const value = JSON.parse(raw);
    return value?.access ? { access: value.access, refresh: value.refresh || "" } : null;
  } catch {
    return null;
  }
}

export function saveSession(tokens) {
  try {
    window.sessionStorage.setItem(
      SESSION_KEY,
      JSON.stringify({ access: tokens.access, refresh: tokens.refresh || "" }),
    );
  } catch {
    // Private browsing or disabled storage: the current navigation still succeeds.
  }
}

export function clearSession() {
  try {
    window.sessionStorage.removeItem(SESSION_KEY);
  } catch {
    // Nothing else to clear.
  }
}

export async function refreshSession() {
  const current = loadSession();
  if (!current?.refresh) return null;
  try {
    const tokens = await apiFetch("/auth/token/refresh/", {
      method: "POST",
      body: JSON.stringify({ refresh: current.refresh }),
    });
    const next = { access: tokens.access, refresh: tokens.refresh || current.refresh };
    saveSession(next);
    return next;
  } catch {
    clearSession();
    return null;
  }
}
