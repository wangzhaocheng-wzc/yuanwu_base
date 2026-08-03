"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { getDictionary } from "./lib/i18n";

const PREFERENCE_KEY = "yuanwu.presentation:v1";
const PresentationContext = createContext(null);

function loadPreferences() {
  if (typeof window === "undefined") return { theme: "dark", locale: "zh" };
  try {
    const saved = JSON.parse(window.localStorage.getItem(PREFERENCE_KEY) || "{}");
    return {
      theme: saved.theme === "light" ? "light" : "dark",
      locale: saved.locale === "en" ? "en" : "zh",
    };
  } catch {
    return { theme: "dark", locale: "zh" };
  }
}

export function PresentationProvider({ children }) {
  const [preferences, setPreferences] = useState(loadPreferences);

  useEffect(() => {
    document.documentElement.dataset.theme = preferences.theme;
    document.documentElement.lang = preferences.locale === "en" ? "en" : "zh-CN";
    try {
      window.localStorage.setItem(PREFERENCE_KEY, JSON.stringify(preferences));
    } catch {
      // Preferences remain available for the current page when storage is unavailable.
    }
  }, [preferences]);

  const value = useMemo(
    () => ({
      ...preferences,
      copy: getDictionary(preferences.locale),
      toggleTheme: () => setPreferences((current) => ({ ...current, theme: current.theme === "dark" ? "light" : "dark" })),
      toggleLocale: () => setPreferences((current) => ({ ...current, locale: current.locale === "zh" ? "en" : "zh" })),
    }),
    [preferences],
  );

  return <PresentationContext.Provider value={value}>{children}</PresentationContext.Provider>;
}

export function usePresentation() {
  const value = useContext(PresentationContext);
  if (!value) throw new Error("usePresentation must be used inside PresentationProvider");
  return value;
}

export function ThemeLocaleControls() {
  const { theme, copy, toggleTheme, toggleLocale } = usePresentation();
  return (
    <div className="preference-controls" aria-label="Display preferences">
      <button type="button" className="icon-button" onClick={toggleTheme} aria-label={theme === "dark" ? copy.themeLight : copy.themeDark}>
        <span aria-hidden="true">{theme === "dark" ? "☼" : "◐"}</span>
        <span>{theme === "dark" ? copy.themeLight : copy.themeDark}</span>
      </button>
      <button type="button" className="icon-button" onClick={toggleLocale}>{copy.language}</button>
    </div>
  );
}

