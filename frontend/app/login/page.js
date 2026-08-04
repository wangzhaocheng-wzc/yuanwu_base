"use client";

import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { apiFetch } from "../lib/api";
import { isDisplayNameValid, normalizeDisplayName } from "../lib/display-name";
import { getSafePostLoginPath } from "../lib/free-course-claim";
import { saveSession } from "../lib/session";
import { usePresentation } from "../presentation-provider";
import SiteHeader from "../site-header";

const copy = {
  zh: { eyebrow: "LEARNER ACCESS", heading: "回来继续，\n你的 AI 实践。", intro: "邮箱是当前主要登录方式；手机号可在后续账号安全页面中选填绑定。", login: "登录", register: "注册", email: "邮箱", password: "密码", username: "昵称（选填）", displayNameHint: "支持中英文、数字、空格、_ 和 -，最多 30 个字符", displayNameInvalid: "昵称仅可包含中英文、数字、空格、_ 和 -，且不超过 30 个字符。", verifyTitle: "验证注册邮箱", verifyIntro: "输入 6 位验证码完成邮箱验证。开发环境开启回显时，验证码会显示在下方。", code: "验证码", verify: "完成验证并登录", working: "正在处理…", devCode: "开发验证码", noDelivery: "验证通知供应商尚未配置，请联系管理员完成验证。", passwordHint: "至少 8 位", registerDone: "邮箱验证成功，正在进入学习中心…" },
  en: { eyebrow: "LEARNER ACCESS", heading: "Welcome back to\nyour AI practice.", intro: "Email is the primary sign-in method. Phone binding remains optional for account security.", login: "Sign in", register: "Register", email: "Email", password: "Password", username: "Display name (optional)", displayNameHint: "Chinese or English letters, numbers, spaces, _ and -; up to 30 characters", displayNameInvalid: "Display name can include Chinese or English letters, numbers, spaces, _ and -.", emailRegistered: "This email is already registered.", verifyTitle: "Verify your email", verifyIntro: "Enter the six-digit code to finish registration. A development code appears below only when explicitly enabled.", code: "Verification code", verify: "Verify and sign in", working: "Working…", devCode: "Development code", noDelivery: "The verification provider is not configured. Contact an administrator to complete verification.", passwordHint: "At least 8 characters", registerDone: "Email verified. Opening your learning center…" },
};

function authErrorMessage(error, text) {
  if (error.payload?.display_name || error.payload?.username) return text.displayNameInvalid;
  return error.message;
}

export default function LoginPage() {
  return <Suspense fallback={<main><SiteHeader /><div className="auth-layout shell"><div className="state-card">Loading…</div></div></main>}><LoginPageContent /></Suspense>;
}

function LoginPageContent() {
  const { locale } = usePresentation();
  const text = copy[locale];
  const router = useRouter();
  const searchParams = useSearchParams();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ email: "", password: "", displayName: "" });
  const [verification, setVerification] = useState({ challengeId: null, code: "", debugCode: "" });
  const [status, setStatus] = useState({ pending: false, message: "", error: false });

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function login() {
    const tokens = await apiFetch("/auth/login/", { method: "POST", body: JSON.stringify({ email: form.email, password: form.password }) });
    saveSession(tokens);
    router.push(getSafePostLoginPath(searchParams.get("next")));
  }

  async function submit(event) {
    event.preventDefault();
    setStatus({ pending: true, message: "", error: false });
    try {
      if (mode === "login") {
        await login();
        return;
      }
      const registrationPayload = { email: form.email, password: form.password };
      const displayName = normalizeDisplayName(form.displayName);
      if (!isDisplayNameValid(displayName)) {
        setStatus({ pending: false, message: text.displayNameInvalid, error: true });
        return;
      }
      if (displayName) registrationPayload.display_name = displayName;
      const registration = await apiFetch("/auth/register/", { method: "POST", body: JSON.stringify(registrationPayload) });
      setVerification({ challengeId: registration.challenge_id, code: registration.debug_code || "", debugCode: registration.debug_code || "" });
      setMode("verify");
      setStatus({ pending: false, message: registration.debug_code ? "" : text.noDelivery, error: !registration.debug_code });
    } catch (error) {
      setStatus({ pending: false, message: authErrorMessage(error, text), error: true });
    }
  }

  async function verify(event) {
    event.preventDefault();
    setStatus({ pending: true, message: "", error: false });
    try {
      await apiFetch("/auth/identities/verify/", { method: "POST", body: JSON.stringify({ challenge_id: verification.challengeId, code: verification.code }) });
      setStatus({ pending: true, message: text.registerDone, error: false });
      await login();
    } catch (error) {
      setStatus({ pending: false, message: error.message, error: true });
    }
  }

  return <main><SiteHeader /><div className="auth-layout shell"><section className="auth-story"><p className="eyebrow">{text.eyebrow}</p><h1>{text.heading.split("\n").map((line) => <span key={line}>{line}</span>)}</h1><p>{text.intro}</p><div className="auth-art" aria-hidden="true"><i /><i /><i /><b>AI</b></div></section><section className="auth-card">
    {mode !== "verify" ? <><div className="segmented"><button type="button" className={mode === "login" ? "active" : ""} onClick={() => setMode("login")}>{text.login}</button><button type="button" className={mode === "register" ? "active" : ""} onClick={() => setMode("register")}>{text.register}</button></div><form onSubmit={submit}>{mode === "register" ? <label>{text.username}<input name="displayName" value={form.displayName} onChange={updateField} autoComplete="nickname" /><small>{text.displayNameHint}</small></label> : null}<label>{text.email}<input name="email" type="email" required value={form.email} onChange={updateField} autoComplete="email" /></label><label>{text.password}<input name="password" type="password" minLength={8} required value={form.password} onChange={updateField} autoComplete={mode === "login" ? "current-password" : "new-password"} /><small>{text.passwordHint}</small></label><button className="button wide" disabled={status.pending}>{status.pending ? text.working : mode === "login" ? text.login : text.register}</button></form></> : <form onSubmit={verify}><p className="eyebrow">EMAIL VERIFICATION</p><h2>{text.verifyTitle}</h2><p>{text.verifyIntro}</p><label>{text.code}<input inputMode="numeric" pattern="[0-9]{6}" maxLength={6} required value={verification.code} onChange={(event) => setVerification((current) => ({ ...current, code: event.target.value }))} /></label>{verification.debugCode ? <div className="debug-code"><span>{text.devCode}</span><strong>{verification.debugCode}</strong></div> : null}<button className="button wide" disabled={status.pending}>{status.pending ? text.working : text.verify}</button></form>}
    {status.message ? <p className={`form-message ${status.error ? "error" : ""}`} role="status">{status.message}</p> : null}
  </section></div></main>;
}
