export const DISPLAY_NAME_PATTERN = /^[A-Za-z0-9\u3400-\u9fff _-]+$/u;
export const DISPLAY_NAME_MAX_LENGTH = 30;

export function normalizeDisplayName(value) {
  return String(value || "").trim();
}

export function isDisplayNameValid(value) {
  const normalized = normalizeDisplayName(value);
  return !normalized || (
    normalized.length <= DISPLAY_NAME_MAX_LENGTH
    && DISPLAY_NAME_PATTERN.test(normalized)
  );
}
