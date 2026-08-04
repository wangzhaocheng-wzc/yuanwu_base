import { apiFetch } from "./api.js";

export function buildFreeClaimLoginPath(slug) {
  return `/login?next=${encodeURIComponent(`/courses/${slug}?claim=1`)}`;
}

export function getSafePostLoginPath(next) {
  return next && next.startsWith("/") && !next.startsWith("//") && !next.startsWith("/\\") ? next : "/learning";
}

export function claimFreeCourse({ slug, token, request = apiFetch }) {
  return request(`/courses/${slug}/claim/`, { method: "POST", token });
}
