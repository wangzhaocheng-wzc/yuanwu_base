"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { getDictionary } from "./lib/i18n";
import { DEFAULT_PREFERENCES, loadPreferences, savePreferences } from "./lib/preferences";

const PresentationContext = createContext(null);

export function PresentationProvider({ children }) {
  const [preferences, setPreferences] = useState(DEFAULT_PREFERENCES);
  const [preferencesReady, setPreferencesReady] = useState(false);

  useEffect(() => {
    setPreferences(loadPreferences());
    setPreferencesReady(true);
  }, []);

  useEffect(() => {
    if (!preferencesReady) return;
    document.documentElement.dataset.theme = preferences.theme;
    document.documentElement.lang = preferences.locale === "en" ? "en" : "zh-CN";
    savePreferences(preferences);
  }, [preferences, preferencesReady]);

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
