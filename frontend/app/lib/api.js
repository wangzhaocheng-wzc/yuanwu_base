export class ApiError extends Error {
  constructor(message, status, payload) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.payload = payload;
  }
}

function firstError(payload) {
  if (!payload) return "服务暂时不可用，请稍后重试。";
  if (typeof payload === "string") return payload;
  if (payload.detail) return payload.detail;
  const firstValue = Object.values(payload)[0];
  if (Array.isArray(firstValue)) return firstValue[0];
  if (typeof firstValue === "string") return firstValue;
  return "请求未完成，请检查输入后重试。";
}

export async function apiFetch(path, { token, responseType = "json", ...options } = {}) {
  const headers = new Headers(options.headers || {});
  const isFormData = typeof FormData !== "undefined" && options.body instanceof FormData;
  if (options.body && !isFormData && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (typeof document !== "undefined" && !headers.has("Accept-Language")) {
    headers.set("Accept-Language", document.documentElement.lang || "zh-CN");
  }

  let result;
  try {
    result = await fetch(`/api${path}`, { ...options, headers });
  } catch {
    throw new ApiError("无法连接课程服务，请确认后端已启动。", 0, null);
  }

  const payload = responseType === "blob"
    ? await result.blob().catch(() => null)
    : await result.json().catch(() => null);
  if (!result.ok) throw new ApiError(firstError(payload), result.status, payload);
  return payload;
}
