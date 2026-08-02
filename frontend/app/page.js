import Link from "next/link";

const outcomes = ["会议记录整理", "经营数据分析与汇报PPT", "企业知识库与新人交接", "资讯日报与文案助手"];

export default function HomePage() {
  return <main><nav><strong>AI实战学院</strong><span>企业AI能力训练系统</span><Link href="/courses">课程</Link><Link href="/login">学员登录</Link></nav><section className="hero"><p>ENTERPRISE AI PRACTICE</p><h1>让企业非技术团队<br/>把 AI 用进真实工作</h1><p className="intro">围绕会议、经营分析、汇报PPT、知识库与内容自动化，让团队带着真实任务学习并复核AI结果。</p><div><Link className="button" href="/courses">查看实战课程</Link><Link className="ghost" href="/login">进入学习中心</Link></div></section><section><p>LEARNING OUTPUTS</p><h2>不是认识工具，而是完成工作成果</h2><div className="grid">{outcomes.map((item, index) => <article key={item}><span>0{index + 1}</span><h3>{item}</h3><p>围绕真实业务材料、AI协作与人工复核组织练习。</p></article>)}</div></section></main>;
}

