"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [message, setMessage] = useState(""); const router = useRouter();
  async function submit(event) { event.preventDefault(); setMessage("登录接口将在后端启动后连接。"); if (email && password) router.push("/learning"); }
  return <main className="auth"><section><p>LEARNER ACCESS</p><h1>回来继续<br/>你的AI实践。</h1><p>手机号可选绑定，用于账号安全验证。</p></section><form onSubmit={submit}><h2>登录AI实战学院</h2><label>邮箱<input type="email" required value={email} onChange={(event) => setEmail(event.target.value)} /></label><label>密码<input type="password" required value={password} onChange={(event) => setPassword(event.target.value)} /></label><button className="button">登录</button><p>{message}</p></form></main>;
}

