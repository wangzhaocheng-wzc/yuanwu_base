"use client";

import Link from "next/link";
import SiteHeader from "./site-header";
import { usePresentation } from "./presentation-provider";

const homeCopy = {
  zh: {
    eyebrow: "ENTERPRISE AI PRACTICE · ONLINE",
    title: "让企业非技术团队，\n把 AI 用进真实工作",
    intro: "围绕会议、经营分析、汇报 PPT、知识库与内容自动化，让团队带着真实任务学习，并知道如何复核 AI 的结果。",
    primary: "查看实战课程",
    secondary: "进入学习中心",
    proof: ["真实企业场景", "8 节项目式课程", "直播学员直接开通"],
    outcomesEyebrow: "LEARNING OUTPUTS",
    outcomesTitle: "学习的终点，是完成一件真实工作",
    outcomesIntro: "从理解 AI 到使用智能体完成任务，每一个模块都对应可带回业务现场的方法。",
    outcomes: [
      ["会议记录整理", "将录音与散乱笔记转成结构清晰、可追踪的会议纪要。"],
      ["经营数据与汇报 PPT", "从原始经营数据中提炼结论，并形成可复核的汇报材料。"],
      ["企业知识库与交接", "把分散经验整理为新人可查询、可执行的知识体系。"],
      ["资讯日报与文案助手", "建立稳定的资讯处理与内容生产工作流。"],
    ],
  },
  en: {
    eyebrow: "ENTERPRISE AI PRACTICE · ONLINE",
    title: "Help non-technical teams\nput AI into real work",
    intro: "Learn through meetings, business analysis, presentation decks, knowledge bases and content workflows—with human review built in.",
    primary: "Explore the course",
    secondary: "Open learning center",
    proof: ["Real business scenarios", "8 project-based lessons", "Direct access for live learners"],
    outcomesEyebrow: "LEARNING OUTPUTS",
    outcomesTitle: "Learning ends with real work completed",
    outcomesIntro: "Every module turns AI concepts into a method your team can take back to daily operations.",
    outcomes: [
      ["Meeting summaries", "Turn recordings and rough notes into structured, accountable minutes."],
      ["Analysis and presentation decks", "Extract conclusions from operating data and build reviewable presentations."],
      ["Knowledge and onboarding", "Organize scattered experience into an actionable internal knowledge base."],
      ["Daily briefs and copy assistant", "Build repeatable workflows for research and content production."],
    ],
  },
};

export default function HomePage() {
  const { locale } = usePresentation();
  const text = homeCopy[locale];
  return (
    <main>
      <SiteHeader />
      <section className="hero shell">
        <div className="hero-copy">
          <p className="eyebrow">{text.eyebrow}</p>
          <h1>{text.title.split("\n").map((line) => <span key={line}>{line}</span>)}</h1>
          <p className="intro">{text.intro}</p>
          <div className="actions">
            <Link className="button" href="/courses">{text.primary}</Link>
            <Link className="ghost" href="/learning">{text.secondary}</Link>
          </div>
          <ul className="proof-list">{text.proof.map((item) => <li key={item}>{item}</li>)}</ul>
        </div>
        <div className="hero-console" aria-hidden="true">
          <div className="console-top"><span>YUANWU / AI WORKSPACE</span><i /></div>
          <div className="orbit-stage"><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="core">AI</div></div>
          <div className="signal-row"><span>MEETING</span><span>DATA</span><span>KNOWLEDGE</span><span>CONTENT</span></div>
        </div>
      </section>
      <section className="section shell">
        <div className="section-heading"><div><p className="eyebrow">{text.outcomesEyebrow}</p><h2>{text.outcomesTitle}</h2></div><p>{text.outcomesIntro}</p></div>
        <div className="outcome-grid">{text.outcomes.map(([title, description], index) => <article className="glass-card" key={title}><span className="index">0{index + 1}</span><h3>{title}</h3><p>{description}</p></article>)}</div>
      </section>
    </main>
  );
}

