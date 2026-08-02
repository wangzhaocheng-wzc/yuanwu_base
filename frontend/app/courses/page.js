import Link from "next/link";

export default function CoursesPage() {
  return <main><nav><Link href="/">AI实战学院</Link><Link href="/login">学员登录</Link></nav><section className="panel"><p>WORKBUDDY × CODEX</p><h1>企业AI智能体实战课</h1><p>8节课程 · 约20小时 · 购买后立即开放 · ¥239</p><ol>{["AI办公时代与企业智能体认知", "WorkBuddy安装与核心功能", "经营数据分析与汇报PPT生成", "企业会议记录整理", "企业知识库与新人交接自动化", "AI安全与结果复核", "Codex工具基础入门", "资讯日报与文案助手"].map((lesson) => <li key={lesson}>{lesson}</li>)}</ol><Link className="button" href="/login">登录后继续学习</Link></section></main>;
}

