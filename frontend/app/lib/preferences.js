export const PREFERENCE_KEY = "yuanwu.presentation:v1";
export const DEFAULT_PREFERENCES = { theme: "dark", locale: "zh" };

export function loadPreferences() {
  if (typeof window === "undefined") return DEFAULT_PREFERENCES;
  try {
    const saved = JSON.parse(window.localStorage.getItem(PREFERENCE_KEY) || "{}");
    return {
      theme: saved.theme === "light" ? "light" : "dark",
      locale: saved.locale === "en" ? "en" : "zh",
    };
  } catch {
    return DEFAULT_PREFERENCES;
  }
}

export function savePreferences(preferences) {
  try {
    window.localStorage.setItem(PREFERENCE_KEY, JSON.stringify(preferences));
  } catch {
    // Preferences remain available for the current page when storage is unavailable.
  }
}
