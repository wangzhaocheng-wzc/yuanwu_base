import assert from "node:assert/strict";
import test from "node:test";

import { getDictionary } from "../app/lib/i18n.js";
import { DEFAULT_PREFERENCES, loadPreferences, savePreferences } from "../app/lib/preferences.js";
import { clearSession, loadSession, saveSession } from "../app/lib/session.js";

function storageDouble() {
  const values = new Map();
  return {
    getItem: (key) => values.get(key) ?? null,
    removeItem: (key) => values.delete(key),
    setItem: (key, value) => values.set(key, value),
  };
}

test("presentation preferences persist only supported theme and locale values", () => {
  global.window = { localStorage: storageDouble(), sessionStorage: storageDouble() };
  savePreferences({ theme: "light", locale: "en" });
  assert.deepEqual(loadPreferences(), { theme: "light", locale: "en" });
  window.localStorage.setItem("yuanwu.presentation:v1", JSON.stringify({ theme: "unknown", locale: "unknown" }));
  assert.deepEqual(loadPreferences(), DEFAULT_PREFERENCES);
});

test("shared dictionary switches languages and falls back to Chinese", () => {
  assert.equal(getDictionary("en").navCourses, "Courses");
  assert.equal(getDictionary("unsupported").navCourses, "课程");
});

test("session storage keeps minimal tokens and clears them", () => {
  global.window = { localStorage: storageDouble(), sessionStorage: storageDouble() };
  saveSession({ access: "access-token", refresh: "refresh-token", email: "private@example.com" });
  assert.deepEqual(loadSession(), { access: "access-token", refresh: "refresh-token" });
  clearSession();
  assert.equal(loadSession(), null);
});
