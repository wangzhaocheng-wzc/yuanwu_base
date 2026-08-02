/* PROTOTYPE — throwaway UI code.
 * The selected public homepage is bilingual and supports light/dark themes.
 * Eight screens use simulated in-memory state and no external services.
 */

const app = document.getElementById('app');
const variants = {
  A: '企业可信型',
  B: '成果叙事型',
  C: 'AI工作台型'
};

const lessons = [
  'AI办公时代与企业智能体认知',
  'WorkBuddy安装与核心功能',
  'WorkBuddy实战：经营数据分析与汇报PPT生成',
  'WorkBuddy实战：企业会议记录整理',
  'WorkBuddy实战：企业知识库与新人交接自动化',
  'AI安全与结果复核实操',
  'Codex工具基础入门与桌面宠物实战',
  'Codex实战：资讯日报自动化与文案助手构建'
];

const lessonsEn = [
  'AI at Work and Enterprise Agent Foundations',
  'WorkBuddy Setup and Core Features',
  'WorkBuddy: Business Analysis and Presentation Generation',
  'WorkBuddy: Enterprise Meeting Notes',
  'WorkBuddy: Knowledge Base and Onboarding Automation',
  'AI Safety and Human Review',
  'Codex Foundations and Desktop Pet Project',
  'Codex: Automated Digest and Writing Assistant'
];

const initialParams = new URLSearchParams(window.location.search);

function readPreference(key, fallback) {
  try {
    return window.localStorage.getItem(key) || fallback;
  } catch (error) {
    return fallback;
  }
}

function writePreference(key, value) {
  try {
    window.localStorage.setItem(key, value);
  } catch (error) {
    // The prototype still works when storage is unavailable.
  }
}

const systemTheme = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
const storedTheme = readPreference('ai-course-theme', systemTheme);
const storedLang = readPreference('ai-course-lang', 'zh');
const state = {
  variant: variants[initialParams.get('variant')] ? initialParams.get('variant') : 'A',
  screen: initialParams.get('screen') || 'home',
  theme: ['light', 'dark'].includes(storedTheme) ? storedTheme : systemTheme,
  lang: ['zh', 'en'].includes(storedLang) ? storedLang : 'zh',
  authMode: 'phone',
  payment: 'wechat',
  lesson: 2,
  previewMode: false,
  playing: false,
  progress: 34,
  subtitle: true,
  speed: '1.0x',
  practiceGoal: '把本月经营数据整理成一页管理层汇报',
  todos: [
    { id: 1, text: '准备一份脱敏经营数据', done: true },
    { id: 2, text: '用WorkBuddy完成趋势分析', done: false }
  ],
  leadSubmitted: false,
  leadFollowing: false,
  adminTab: 'leads',
  batchStatus: 'draft',
  selectedCourses: ['企业AI智能体实战课：WorkBuddy与Codex']
};

let playTimer = null;
let revealObserver = null;

function t(zh, en) {
  return state.lang === 'en' ? en : zh;
}

function applyPreferences() {
  document.documentElement.dataset.theme = state.theme;
  document.documentElement.lang = state.lang === 'en' ? 'en' : 'zh-CN';
  document.documentElement.style.colorScheme = state.theme;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function updateUrl() {
  const params = new URLSearchParams();
  params.set('variant', state.variant);
  params.set('screen', state.screen);
  window.history.replaceState({}, '', '?' + params.toString());
}

function go(screen) {
  state.screen = screen;
  state.playing = false;
  stopPlayTimer();
  updateUrl();
  window.scrollTo(0, 0);
  render();
}

function setVariant(variant) {
  if (!variants[variant]) return;
  state.variant = variant;
  state.screen = 'home';
  updateUrl();
  render();
}

function cycleVariant(direction) {
  const keys = Object.keys(variants);
  const current = keys.indexOf(state.variant);
  const next = (current + direction + keys.length) % keys.length;
  setVariant(keys[next]);
}

function stopPlayTimer() {
  if (playTimer) {
    window.clearInterval(playTimer);
    playTimer = null;
  }
}

function startPlayTimer() {
  stopPlayTimer();
  if (!state.playing) return;
  playTimer = window.setInterval(function () {
    if (state.screen !== 'player' || !state.playing) {
      stopPlayTimer();
      return;
    }
    state.progress = Math.min(100, state.progress + 1);
    const bar = document.querySelector('[data-player-progress]');
    const label = document.querySelector('[data-player-time]');
    if (bar) bar.style.width = state.progress + '%';
    const totalSeconds = state.previewMode ? 1200 : 8880;
    const totalLabel = state.previewMode ? '00:20:00' : '02:28:00';
    if (label) label.textContent = formatTime(state.progress, totalSeconds) + ' / ' + totalLabel;
    if (state.progress >= 100) {
      state.playing = false;
      stopPlayTimer();
      render();
    }
  }, 900);
}

function formatTime(progress, totalSeconds) {
  const total = Math.round(((totalSeconds || 8880) * progress) / 100);
  const hours = String(Math.floor(total / 3600)).padStart(2, '0');
  const minutes = String(Math.floor((total % 3600) / 60)).padStart(2, '0');
  const seconds = String(total % 60).padStart(2, '0');
  return hours + ':' + minutes + ':' + seconds;
}

function prototypeNotice() {
  return '<div class="prototype-notice"><strong>' + t('交互原型', 'INTERACTIVE PROTOTYPE') + '</strong><span>' + t('品牌与数据均为占位，不连接真实支付、视频或数据库', 'Brand and data are placeholders. No real payments, video or database connections.') + '</span></div>';
}

function brandButton(extraClass) {
  return '<button class="brand ' + (extraClass || '') + '" data-nav="home" aria-label="' + t('返回首页', 'Back to home') + '">' +
    '<span class="brand-mark">AI</span>' +
    '<span class="brand-copy"><strong>' + t('AI实战学院', 'AI Practice Lab') + '</strong><small>' + t('品牌占位 · AI Agent Learning', 'Brand placeholder · AI Agent Learning') + '</small></span>' +
    '</button>';
}

function header(active) {
  const themeControl =
    '<button class="utility-button theme-toggle" data-action="theme-toggle" aria-label="' + t('切换深浅色主题', 'Toggle color theme') + '" title="' + t('切换深浅色', 'Toggle theme') + '"><span aria-hidden="true">' + (state.theme === 'dark' ? '☼' : '◐') + '</span></button>';
  const publicControls = ['home', 'course', 'enterprise'].includes(state.screen) ?
    '<div class="utility-switches" aria-label="' + t('显示设置', 'Display settings') + '">' +
      themeControl +
      '<button class="utility-button lang-toggle" data-action="lang-toggle" aria-label="' + t('切换为英文', 'Switch to Chinese') + '">' + (state.lang === 'zh' ? 'EN' : '中') + '</button>' +
    '</div>' : '<div class="utility-switches utility-switches-compact" aria-label="显示设置">' + themeControl + '</div>';
  return '<header class="site-header">' +
    '<div class="container header-inner">' +
      brandButton('') +
      '<nav class="nav-links" aria-label="' + t('主导航', 'Main navigation') + '">' +
        '<button class="nav-link" data-home-section="solutions">' + t('解决方案', 'Solutions') + '</button>' +
        '<button class="nav-link" data-home-section="scenarios">' + t('培训场景', 'Use cases') + '</button>' +
        '<button class="nav-link ' + (active === 'course' ? 'active' : '') + '" data-nav="course">' + t('实战课程', 'Course') + '</button>' +
        '<button class="nav-link" data-home-section="cases">' + t('企业案例', 'Cases') + '</button>' +
        '<button class="nav-link" data-home-section="about">' + t('关于我们', 'About') + '</button>' +
        '<button class="nav-link learner-entry" data-nav="learning">' + t('学员回放', 'Replay') + '</button>' +
      '</nav>' +
      '<div class="header-actions">' +
        publicControls +
        '<button class="btn btn-brand btn-sm" data-nav="enterprise">' + t('咨询企业培训', 'Talk to us') + '</button>' +
      '</div>' +
    '</div>' +
  '</header>';
}

function footer() {
  return '<footer class="footer" id="about">' +
    '<div class="container footer-grid">' +
      '<div>' +
        brandButton('') +
        '<p class="footer-intro">' + t('面向企业非技术团队的AI实战培训。用真实工作任务理解AI，并把方法带回业务现场。', 'Hands-on AI training for non-technical teams, built around real work and transferable methods.') + '</p>' +
      '</div>' +
      '<div><h4>' + t('课程与服务', 'Courses & services') + '</h4><button data-nav="enterprise">' + t('企业AI培训', 'Enterprise AI training') + '</button><button data-nav="course">' + t('实战课程', 'Hands-on course') + '</button><button data-nav="learning">' + t('学员回放', 'Learner replay') + '</button></div>' +
      '<div><h4>' + t('联系', 'Contact') + '</h4><button data-action="toast" data-message="' + t('品牌、客服微信与邮箱待正式配置', 'Brand and contact details are pending.') + '">' + t('商务合作', 'Business enquiry') + '</button><button data-action="toast" data-message="' + t('隐私政策将在正式版上线前补充', 'The privacy policy will be added before launch.') + '">' + t('隐私政策', 'Privacy') + '</button><p>' + t('品牌与讲师信息待定', 'Brand and instructor details pending') + '</p></div>' +
    '</div>' +
    '<div class="container footer-bottom"><span>' + t('AI实战学院 · 网页原型', 'AI Practice Lab · Web prototype') + '</span><span>' + t('企业培训在线下签约，官网用于咨询与课程服务', 'Enterprise agreements are completed offline; this site supports enquiries and learning.') + '</span></div>' +
  '</footer>';
}

function switcher() {
  const local = ['localhost', '127.0.0.1', ''].includes(window.location.hostname);
  if (!local || state.screen !== 'home') return '';
  return '<div class="prototype-switcher" role="group" aria-label="首页设计方案切换">' +
    '<button class="switcher-arrow" data-action="variant-prev" aria-label="上一个方案">←</button>' +
    '<div class="switcher-label">' + state.variant + ' · ' + variants[state.variant] + '</div>' +
    '<button class="switcher-arrow" data-action="variant-next" aria-label="下一个方案">→</button>' +
  '</div>';
}

function homeA() {
  return '<div class="page home-a public-page tech-public-page">' +
    prototypeNotice() + header('home') +
    '<main>' +
      '<section class="hero">' +
        '<div class="tech-ambient" aria-hidden="true"><i></i><i></i><i></i></div>' +
        '<div class="container hero-grid">' +
          '<div class="hero-copy" data-reveal>' +
            '<div class="hero-status"><i></i><span>' + t('企业AI能力训练系统', 'ENTERPRISE AI ENABLEMENT SYSTEM') + '</span><small>ONLINE</small></div>' +
            '<h1 class="display">' + t('让企业非技术团队，<br>把AI用进真实工作', 'Turn AI into<br>real work outcomes') + '</h1>' +
            '<p>' + t('不从复杂术语开始。围绕会议、经营分析、汇报PPT、企业知识库和内容自动化，带团队用WorkBuddy与Codex完成看得见的工作成果。', 'Skip the jargon. Use WorkBuddy and Codex to turn meetings, business analysis, presentations, knowledge and content workflows into visible outcomes.') + '</p>' +
            '<div class="hero-actions">' +
              '<button class="btn btn-brand tech-primary" data-action="scroll-lead">' + t('启动企业培训咨询', 'Start an enterprise enquiry') + '<span aria-hidden="true">↗</span></button>' +
              '<button class="btn btn-secondary tech-secondary" data-nav="course">' + t('探索实战课程', 'Explore the course') + '<span aria-hidden="true">→</span></button>' +
            '</div>' +
            '<div class="hero-meta"><span><b>01</b>' + t('线下方案沟通', 'Offline scoping') + '</span><span><b>02</b>' + t('真实场景训练', 'Scenario training') + '</span><span><b>03</b>' + t('线上回放复习', 'Online replay') + '</span></div>' +
          '</div>' +
          '<aside class="hero-fieldnote" data-reveal aria-label="' + t('企业AI训练路径示意', 'Enterprise AI training path') + '">' +
            '<div class="fieldnote-head"><span>AI WORKFLOW / 01</span><small>' + t('实时演示', 'LIVE MODULE') + '</small></div>' +
            '<div class="ai-orbit-stage" aria-hidden="true">' +
              '<div class="ai-core"><span>AI</span><small>AGENT</small></div>' +
              '<i class="orbit orbit-one"><b></b></i><i class="orbit orbit-two"><b></b></i><i class="orbit orbit-three"><b></b></i>' +
              '<span class="signal-tag signal-data">DATA</span><span class="signal-tag signal-ppt">PPT</span><span class="signal-tag signal-knowledge">KB</span>' +
            '</div>' +
            '<div class="fieldnote-focus"><span class="focus-index">01</span><div><small>' + t('当前训练场景', 'ACTIVE SCENARIO') + '</small><h2>' + t('经营数据分析<br>与汇报PPT生成', 'Business analysis<br>& presentation') + '</h2></div></div>' +
            '<div class="fieldnote-scenes"><span>' + t('会议整理', 'MEETINGS') + '</span><span>' + t('知识交接', 'KNOWLEDGE') + '</span><span>' + t('资讯与文案', 'CONTENT') + '</span></div>' +
          '</aside>' +
        '</div>' +
      '</section>' +
      '<section class="problem-section" id="scenarios" data-reveal><div class="container problem-layout">' +
        '<div class="section-heading"><span class="section-kicker">01 / ' + t('问题诊断', 'THE GAP') + '</span><h2>' + t('团队听懂了概念，<br>回到岗位还是不会用', 'Your team understands AI.<br>Work still stays the same.') + '</h2></div>' +
        '<div class="problem-list">' +
          '<article><span>01</span><div><h3>' + t('工具很多，不知道从哪里开始', 'Too many tools, no clear starting point') + '</h3><p>' + t('缺少与岗位任务对应的选择路径，学习容易停在体验工具。', 'Without a role-based path, learning stops at trying tools.') + '</p></div></article>' +
          '<article><span>02</span><div><h3>' + t('会写提示词，却做不完一个项目', 'Prompts work, but projects never finish') + '</h3><p>' + t('缺少从材料准备、AI协作到人工复核的完整工作流程。', 'Teams lack an end-to-end workflow from inputs to review.') + '</p></div></article>' +
          '<article><span>03</span><div><h3>' + t('案例精彩，但迁移不到自己业务', 'Great demos do not transfer to real work') + '</h3><p>' + t('没有围绕企业真实问题练习，培训结束后难以继续使用。', 'Practice must start from actual business problems to stick.') + '</p></div></article>' +
        '</div>' +
      '</div></section>' +
      '<section class="outcomes-section" data-reveal><div class="container">' +
        '<div class="section-heading horizontal"><div><span class="section-kicker">02 / ' + t('工作成果', 'OUTCOME ENGINE') + '</span><h2>' + t('从四类高频场景开始', 'Start with four high-frequency workflows') + '</h2></div><p>' + t('课程用企业工作中的具体输入与输出来组织练习，让非技术人员知道每一步要做什么、如何复核。', 'Training is organised around real inputs and outputs, so non-technical teams know what to do and what to review.') + '</p></div>' +
        '<div class="outcome-rows">' +
          outcomeRow('01', t('企业会议', 'Meetings'), t('录音、纪要与讨论材料', 'Recordings and notes'), t('结构化记录与行动项', 'Structured notes and actions')) +
          outcomeRow('02', t('经营分析', 'Business analysis'), t('脱敏经营数据与业务背景', 'Sanitised business data'), t('分析结论与汇报PPT', 'Insights and presentation')) +
          outcomeRow('03', t('知识交接', 'Knowledge transfer'), t('制度、流程与岗位资料', 'Policies and role materials'), t('企业知识库与新人手册', 'Knowledge base and onboarding')) +
          outcomeRow('04', t('内容生产', 'Content operations'), t('资讯来源与业务观点', 'Sources and business views'), t('日报与文案助手工作流', 'Digest and writing workflows')) +
        '</div>' +
      '</div></section>' +
      '<section class="solutions-section" id="solutions" data-reveal><div class="container">' +
        '<div class="section-heading"><span class="section-kicker">03 / ' + t('解决方案', 'SOLUTIONS') + '</span><h2>' + t('团队培训与个人学习，<br>进入同一套实战系统', 'One practice system.<br>Two ways to enter.') + '</h2></div>' +
        '<div class="solution-layout">' +
          '<article class="solution-primary"><span class="solution-no">01</span><div><p class="solution-label">ENTERPRISE MODE</p><h3>' + t('根据团队角色与业务问题，设计能带回岗位的训练', 'Design training around roles and real business problems') + '</h3><p>' + t('从AI通识、安全复核到WorkBuddy与Codex场景实践，在线下确认培训范围、人数与交付方式。', 'Combine AI literacy, safe review and WorkBuddy or Codex practice. Scope and delivery are confirmed offline.') + '</p><button class="text-link" data-nav="enterprise">' + t('进入企业培训方案', 'Explore enterprise training') + '<span aria-hidden="true">→</span></button></div></article>' +
          '<article class="solution-secondary"><span class="solution-no">02</span><div><p class="solution-label">LEARNER MODE</p><h3>' + t('按自己的节奏完成项目练习', 'Build projects at your own pace') + '</h3><p>' + t('支持课程购买、试看、永久回放与学习进度记录。', 'Purchase, preview, permanent replay and learning progress in one place.') + '</p><button class="text-link" data-nav="course">' + t('打开课程', 'Open the course') + '<span aria-hidden="true">→</span></button></div></article>' +
        '</div>' +
      '</div></section>' +
      '<section class="flagship-section" data-reveal><div class="container flagship-layout">' +
        '<div class="flagship-copy"><span class="section-kicker light">04 / FLAGSHIP PROGRAM</span><h2>WorkBuddy<br>' + t('企业实战课程', 'Enterprise Practice') + '</h2><p>' + t('为企业中非技术人员设计，覆盖AI办公认知、WorkBuddy企业场景、AI安全复核与Codex项目实践。', 'Designed for non-technical professionals, covering AI at work, WorkBuddy scenarios, safe review and Codex projects.') + '</p><div class="course-facts"><span><strong>8</strong> ' + t('节正式课', 'lessons') + '</span><span><strong>20</strong> ' + t('小时预计时长', 'estimated hours') + '</span><span><strong>20</strong> ' + t('分钟试看', 'minute preview') + '</span></div><button class="btn btn-accent" data-nav="course">' + t('查看课程详情', 'View course details') + '</button></div>' +
        '<div class="flagship-outline"><div class="outline-head"><span>' + t('课程模块', 'COURSE MODULES') + '</span><small>WORKBUDDY + CODEX</small></div><ol><li><span>01</span>' + t('企业智能体认知', 'Enterprise AI foundations') + '</li><li><span>02</span>' + t('经营数据与汇报PPT', 'Analysis and presentations') + '</li><li><span>03</span>' + t('会议记录与知识交接', 'Meetings and knowledge') + '</li><li><span>04</span>' + t('资讯日报与文案助手', 'Digest and writing agents') + '</li></ol></div>' +
      '</div></section>' +
      '<section class="case-section" id="cases" data-reveal><div class="container case-placeholder">' +
        '<div><span class="section-kicker">05 / CASE ARCHIVE</span><h2>' + t('真实案例正在准备中', 'Real cases are being prepared') + '</h2><p>' + t('这里将展示培训背景、解决的问题、实施过程与可公开成果。正式上线前没有获得授权的案例不会展示。', 'This area will show training context, problems, delivery and approved outcomes. Nothing will be published without permission.') + '</p></div>' +
        '<div class="case-status"><span>AWAITING VERIFIED DATA</span><strong>' + t('案例位置已预留', 'Case slot reserved') + '</strong><small>' + t('有可公开案例后再上线本区块', 'Hidden in production until a case is approved') + '</small></div>' +
      '</div></section>' +
      '<section class="process-section" data-reveal><div class="container">' +
        '<div class="section-heading horizontal"><div><span class="section-kicker">06 / ' + t('交付流程', 'DELIVERY PROTOCOL') + '</span><h2>' + t('从业务问题开始，<br>而不是从工具清单开始', 'Start with a business problem,<br>not a list of tools') + '</h2></div><p>' + t('平台承担需求收集、课程展示与培训后回放服务，企业销售与方案签约在线下完成。', 'The platform handles enquiries, course information and post-training replay. Sales and agreements are completed offline.') + '</p></div>' +
        '<div class="delivery-steps">' +
          processStep('01', t('提交需求', 'Submit brief'), t('说明团队情况与希望解决的问题。', 'Describe your team and the problem to solve.')) +
          processStep('02', t('需求沟通', 'Scope together'), t('确认对象、场景、范围与交付方式。', 'Confirm audience, scenarios, scope and delivery.')) +
          processStep('03', t('方案与培训', 'Plan and train'), t('线下完成方案、签约与课程交付。', 'Complete planning, agreement and delivery offline.')) +
          processStep('04', t('回放开通', 'Enable replay'), t('按名单批量开通课程并记录进度。', 'Bulk-enable replay and track progress.')) +
        '</div>' +
      '</div></section>' +
      '<section class="home-lead-section" id="lead-section" data-reveal><div class="container lead-cta-layout"><div class="lead-cta-copy"><span class="section-kicker light">07 / START A CONVERSATION</span><h2>' + t('你希望团队先用AI<br>解决哪一个问题？', 'What should your team<br>solve with AI first?') + '</h2><p>' + t('留下基本信息即可。我们会先了解场景，再讨论是否适合培训，以及从哪里开始。', 'Share the essentials. We will understand the scenario first, then discuss whether training fits and where to begin.') + '</p><ul><li>' + t('不要求先确定课程方案', 'No training plan required upfront') + '</li><li>' + t('企业交易在线下完成', 'Enterprise agreements completed offline') + '</li><li>' + t('仅发送必要的事务通知', 'Only essential transactional messages') + '</li></ul></div>' + renderLeadForm('home') + '</div></section>' +
    '</main>' + footer() +
  '</div>';
}

function outcomeRow(no, scene, input, output) {
  return '<article class="outcome-row"><span class="outcome-no">' + no + '</span><h3>' + scene + '</h3><p><small>' + t('输入', 'INPUT') + '</small>' + input + '</p><span class="outcome-arrow" aria-hidden="true">→</span><p><small>' + t('产出', 'OUTPUT') + '</small>' + output + '</p></article>';
}

function renderLeadForm(context) {
  if (state.leadSubmitted) {
    return '<div class="lead-form-shell lead-success"><span class="success-mark">✓</span><h3>' + t('咨询需求已模拟提交', 'Enquiry submitted in the prototype') + '</h3><p>' + t('运营人员会在后台看到一条待联系线索。此原型不会发送真实数据。', 'The operations team would see a new lead. No real data is sent by this prototype.') + '</p><button class="btn btn-secondary" data-nav="course">' + t('继续查看实战课程', 'Continue to the course') + '</button></div>';
  }
  const title = context === 'home' ? t('留下培训需求', 'Share your training brief') : t('提交企业培训需求', 'Submit an enterprise brief');
  return '<div class="lead-form-shell"><div class="lead-form-head"><span>ENTERPRISE TRAINING</span><small>' + t('带 * 为必填项', '* Required') + '</small></div><h3>' + title + '</h3><form id="lead-form"><div class="form-two"><div class="form-group"><label for="company">' + t('企业名称 *', 'Company *') + '</label><input class="field" id="company" required placeholder="' + t('请输入企业名称', 'Company name') + '"></div><div class="form-group"><label for="contact">' + t('联系人 *', 'Contact *') + '</label><input class="field" id="contact" required placeholder="' + t('如何称呼您', 'Your name') + '"></div></div><div class="form-group"><label for="lead-phone">' + t('联系电话 *', 'Phone *') + '</label><input class="field" id="lead-phone" required inputmode="tel" placeholder="' + t('请输入手机号', 'Mobile number') + '"></div><div class="form-group"><label for="need">' + t('希望解决的问题 *', 'Problem to solve *') + '</label><textarea class="field" id="need" required placeholder="' + t('例如：希望业务团队掌握会议整理与经营数据汇报', 'For example: help the business team improve meeting notes and reporting') + '"></textarea></div><label class="check-row"><input id="privacy-check" type="checkbox"><span>' + t('我已阅读并同意隐私政策，允许平台就本次培训咨询联系我。', 'I agree to the privacy policy and to being contacted about this enquiry.') + '</span></label><div id="lead-error" class="form-error" hidden></div><button class="btn btn-accent lead-submit" type="submit">' + t('提交咨询', 'Submit enquiry') + '</button></form></div>';
}

function featureCard(icon, title, copy) {
  return '<article class="card feature-card"><div class="icon-box">' + icon + '</div><h3>' + title + '</h3><p>' + copy + '</p></article>';
}

function homeB() {
  return '<div class="page home-b">' +
    prototypeNotice() + header('home') +
    '<main>' +
      '<section class="editorial-hero">' +
        '<div class="editorial-story">' +
          '<div>' +
            '<div class="eyebrow" style="color:#a94b31">AI不是知识，是新的工作方式</div>' +
            '<h1>让AI从<em>演示</em><br>走进工作现场。</h1>' +
            '<p>不从复杂术语开始。用会议记录、经营数据、企业知识库和资讯日报这些真实任务，建立第一套能用起来的AI工作流程。</p>' +
          '</div>' +
          '<div class="hero-actions"><button class="btn btn-primary" data-nav="course">浏览课程</button><button class="btn btn-ghost" data-nav="enterprise">了解企业培训 →</button></div>' +
        '</div>' +
        '<aside class="editorial-index">' +
          '<div class="index-number">01</div>' +
          '<div><span class="pill" style="background:#3a342f;color:#f2d8cf">本期课程</span><h2>企业AI智能体实战课：WorkBuddy与Codex</h2></div>' +
          '<div class="index-list">' +
            '<div class="index-item"><span>课程长度</span><strong>20小时</strong></div>' +
            '<div class="index-item"><span>正式课程</span><strong>8节</strong></div>' +
            '<div class="index-item"><span>完整体验</span><strong>20分钟</strong></div>' +
            '<div class="index-item"><span>学员入口</span><button class="btn btn-accent btn-sm" data-nav="learning">观看回放</button></div>' +
          '</div>' +
        '</aside>' +
      '</section>' +
      '<section class="story-path"><div class="container">' +
        '<div class="section-title"><h2 style="font-family:Georgia,serif;font-weight:500">从认知到交付，课程围绕一个变化展开</h2></div>' +
        '<div class="path-line">' +
          pathStep('01', '理解', '看懂AI智能体与企业工作的关系。') +
          pathStep('02', '上手', '安装并掌握WorkBuddy核心能力。') +
          pathStep('03', '完成', '跟做会议、数据、知识库与内容案例。') +
          pathStep('04', '迁移', '把方法带回自己的真实业务场景。') +
        '</div>' +
      '</div></section>' +
      '<section class="section-tight"><div class="container" style="display:grid;grid-template-columns:1fr auto;gap:24px;align-items:center;border-top:1px solid #bcb1a2;padding-top:42px">' +
        '<div><div class="eyebrow" style="color:#a94b31">企业服务</div><h2 style="font-family:Georgia,serif;font-size:38px;font-weight:500;margin-bottom:8px">为团队设计一场能落地的AI培训</h2><p style="color:#6c6257">企业在线下成交，官网负责收集需求与建立第一次信任。</p></div>' +
        '<button class="btn btn-primary" data-nav="enterprise">提交培训需求</button>' +
      '</div></section>' +
    '</main>' + footer() + switcher() +
  '</div>';
}

function pathStep(no, title, copy) {
  return '<article class="path-step"><span>' + no + '</span><h3>' + title + '</h3><p>' + copy + '</p></article>';
}

function homeC() {
  return '<div class="page home-c">' +
    prototypeNotice() + header('home') +
    '<main class="container">' +
      '<section class="command-hero">' +
        '<div class="command-copy">' +
          '<div class="eyebrow" style="color:#8af1d3">ENTERPRISE AI FIELD LAB</div>' +
          '<h1>把工作场景<br>编排成<span class="gradient-text">AI能力</span></h1>' +
          '<p>从WorkBuddy到Codex，用真实任务构建你的第一套企业智能体工作流。无需编程基础，跟随案例完成可以看见的工作成果。</p>' +
          '<div class="hero-actions"><button class="btn btn-accent" data-nav="course">启动课程探索</button><button class="btn btn-ghost" style="color:#dbe0fa;border:1px solid #39415e" data-nav="enterprise">企业接入</button></div>' +
        '</div>' +
        '<div class="command-board">' +
          '<div class="board-top"><span>AI WORKBENCH / COURSE-01</span><span>ONLINE</span></div>' +
          '<div class="board-grid">' +
            '<div class="board-rail"><div class="rail-item active">01 · 课程路径</div><div class="rail-item">02 · 会议整理</div><div class="rail-item">03 · 数据分析</div><div class="rail-item">04 · 知识库</div><div class="rail-item">05 · Codex项目</div></div>' +
            '<div class="board-main">' +
              '<div><div class="signal">AI</div><h3>企业AI智能体实战课</h3><p>8个模块，覆盖认知、工具、业务案例、安全复核与Codex项目。</p></div>' +
              '<div><div class="bar" style="background:#262e47"><span style="width:36%;background:linear-gradient(90deg,#7184ff,#b175f2)"></span></div><div style="display:flex;justify-content:space-between;color:#8f99bb;font-size:11px;margin-top:8px"><span>LEARNING PATH</span><span>36%</span></div></div>' +
            '</div>' +
          '</div>' +
        '</div>' +
      '</section>' +
      '<section class="command-modules">' +
        '<div class="module-strip">' +
          moduleCard('MODULE / 01', '个人实战课程', '从课程、试看到永久回放，建立自己的AI项目能力。', 'course') +
          moduleCard('MODULE / 02', '企业培训接入', '提交团队规模、问题和目标，在线下完成方案与交付。', 'enterprise') +
          moduleCard('MODULE / 03', '已购学员回放', '手机或邮箱登录，直接回到已开通的课程。', 'learning') +
        '</div>' +
      '</section>' +
    '</main>' + switcher() +
  '</div>';
}

function moduleCard(code, title, copy, screen) {
  return '<article class="module-card"><small>' + code + '</small><h3>' + title + '</h3><p>' + copy + '</p><button class="btn btn-ghost btn-sm" style="color:#cfd5f5;padding-left:0;margin-top:18px" data-nav="' + screen + '">进入模块 →</button></article>';
}

function renderHome() {
  return homeA();
}

function renderCourse() {
  const activeLessons = state.lang === 'en' ? lessonsEn : lessons;
  const curriculum = activeLessons.map(function (lesson, index) {
    return '<div class="lesson-row"><span class="lesson-no">' + String(index + 1).padStart(2, '0') + '</span><span class="lesson-title">' + lesson + '</span><span class="lesson-duration">' + (index === 0 ? t('含20分钟试看', 'Includes 20-min preview') : index === 2 ? '02:28:00' : t('约2小时', 'About 2 hours')) + '</span></div>';
  }).join('');

  return '<div class="page inner-page public-page tech-public-page course-public-page">' +
    prototypeNotice() + header('course') +
    '<main>' +
      '<section class="page-hero course-page-hero"><div class="container course-hero-grid">' +
        '<div class="course-hero-copy" data-reveal>' +
          '<div class="breadcrumb"><button data-nav="home">' + t('首页', 'Home') + '</button><span>/</span><span>' + t('实战课程', 'Course') + '</span></div>' +
          '<span class="section-kicker">WORKBUDDY / ENTERPRISE PRACTICE</span>' +
          '<h1>' + t('让非技术人员跟着真实任务，完成第一批AI工作成果', 'Build your first AI-powered work outcomes through real tasks') + '</h1>' +
          '<p>' + t('从企业AI认知、WorkBuddy基础操作到会议整理、经营分析、知识交接与Codex项目实践，建立一套可以迁移到自己岗位的方法。', 'Move from AI foundations and WorkBuddy basics to meetings, business analysis, knowledge transfer and Codex projects. Build a method you can take back to work.') + '</p>' +
          '<div class="course-fact-line">' +
            '<span><strong>' + t('8节', '8 lessons') + '</strong><small>' + t('正式课程', 'Full course') + '</small></span>' +
            '<span><strong>' + t('约20小时', 'About 20 hours') + '</strong><small>' + t('预计总时长', 'Estimated length') + '</small></span>' +
            '<span><strong>' + t('20分钟', '20 minutes') + '</strong><small>' + t('免费试看', 'Free preview') + '</small></span>' +
            '<span><strong>' + t('永久有效', 'Permanent') + '</strong><small>' + t('第一版默认', 'V1 access') + '</small></span>' +
          '</div>' +
        '</div>' +
        '<aside class="purchase-card" data-reveal>' +
          '<div class="course-poster"><span>WORKBUDDY × CODEX</span><strong>' + t('企业AI<br>实战课程', 'ENTERPRISE AI<br>PRACTICE') + '</strong><small>' + t('适合企业中非技术人员', 'FOR NON-TECHNICAL PROFESSIONALS') + '</small></div>' +
          '<div class="purchase-label"><span>' + t('个人购买', 'INDIVIDUAL ACCESS') + '</span><small>' + t('购买后立即开放全部章节', 'All lessons unlock immediately') + '</small></div>' +
          '<div class="price">¥239</div>' +
          '<button class="btn btn-brand" data-nav="checkout">' + t('立即购买', 'Buy now') + '</button>' +
          '<button class="btn btn-secondary" data-action="preview-course">' + t('免费体验20分钟', 'Preview 20 minutes free') + '</button>' +
          '<p class="purchase-note">' + t('支持微信支付与支付宝，本页面为模拟原型。', 'WeChat Pay and Alipay supported. This is a prototype.') + '</p>' +
          '<div class="team-purchase"><span>' + t('需要为团队开通？', 'Enrolling a team?') + '</span><button class="text-link" data-nav="enterprise">' + t('咨询企业培训', 'Enterprise enquiry') + ' →</button></div>' +
        '</aside>' +
      '</div></section>' +
      '<section class="course-outcomes" data-reveal><div class="container course-content-grid">' +
        '<div class="section-heading"><span class="section-kicker">01 / ' + t('学习成果', 'LEARNING OUTPUTS') + '</span><h2>' + t('课程围绕可完成的项目组织', 'A course built around projects you can finish') + '</h2><p>' + t('不是只认识工具界面，而是跟随案例经历输入材料、AI协作、人工复核与结果整理。', 'Go beyond the interface: prepare inputs, collaborate with AI, review results and organise the final output.') + '</p></div>' +
        '<div class="course-outcome-list">' +
          '<article><span>01</span><div><h3>' + t('经营数据分析与汇报PPT', 'Business analysis and presentations') + '</h3><p>' + t('整理脱敏数据，形成分析结论与面向管理层的汇报结构。', 'Turn sanitised data into analysis and a management-ready presentation structure.') + '</p></div></article>' +
          '<article><span>02</span><div><h3>' + t('企业会议记录整理', 'Enterprise meeting notes') + '</h3><p>' + t('从会议材料中提取决策、行动项和后续跟进信息。', 'Extract decisions, actions and follow-up information from meeting material.') + '</p></div></article>' +
          '<article><span>03</span><div><h3>' + t('知识库与新人交接', 'Knowledge base and onboarding') + '</h3><p>' + t('把分散制度与流程资料整理成便于查询和交接的结构。', 'Turn fragmented policies and processes into a searchable onboarding structure.') + '</p></div></article>' +
          '<article><span>04</span><div><h3>' + t('资讯日报与文案助手', 'Digest and writing assistant') + '</h3><p>' + t('使用Codex理解自动化项目的构建过程与安全边界。', 'Use Codex to understand automation projects and their safety boundaries.') + '</p></div></article>' +
        '</div>' +
      '</div></section>' +
      '<section class="audience-section" data-reveal><div class="container audience-layout"><div><span class="section-kicker">02 / ' + t('适合人群', 'WHO IT IS FOR') + '</span><h2>' + t('为需要把AI带回工作的人设计', 'For people who need AI to work beyond the classroom') + '</h2></div><div class="audience-copy"><p>' + t('适合企业中的非技术人员、业务负责人，以及需要了解AI Agent并完成具体工作项目的学习者。', 'For non-technical professionals, business leaders and learners who want to understand AI agents through concrete projects.') + '</p><p>' + t('课程不要求编程基础，但需要愿意准备真实或脱敏材料，并对AI结果进行人工复核。', 'No coding background is required. You should be ready to prepare real or sanitised material and review AI outputs.') + '</p></div></div></section>' +
      '<section class="curriculum-section" data-reveal><div class="container"><div class="section-heading horizontal"><div><span class="section-kicker">03 / ' + t('课程目录', 'CURRICULUM') + '</span><h2>' + t('8节正式课程', '8 full lessons') + '</h2></div><p>' + t('购买后立即开放全部章节。播放达到90%只标记为“已观看”，不代表已经掌握。', 'All lessons unlock immediately. Watching 90% marks a lesson as viewed, not mastered.') + '</p></div><div class="curriculum">' + curriculum + '</div></div></section>' +
      '<section class="course-bottom-cta" data-reveal><div class="container"><div><span>LEARNER MODE</span><h2>' + t('先试看20分钟，再决定是否购买', 'Preview 20 minutes before you buy') + '</h2></div><div><button class="btn btn-accent" data-action="preview-course">' + t('开始免费试看', 'Start free preview') + '</button><button class="btn btn-ghost" data-nav="enterprise">' + t('团队培训咨询', 'Enterprise enquiry') + ' →</button></div></div></section>' +
    '</main>' + footer() +
  '</div>';
}

function authFields() {
  if (state.authMode === 'email') {
    return '<div class="form-group"><label for="email">邮箱</label><input class="field" id="email" type="email" value="learner@example.com" required></div>' +
      '<div class="form-group"><label for="password">密码</label><input class="field" id="password" type="password" value="password123" required></div>';
  }
  if (state.authMode === 'google') {
    return '<div class="success-box" style="background:#f4f6ff;border-color:#d5dcff;color:#32417d">Google为可选登录方式。中国大陆网络不可用时，手机号和邮箱登录不受影响。</div>' +
      '<button class="btn btn-secondary" type="submit" style="width:100%;margin-top:18px">G&nbsp;&nbsp;使用Google账号继续</button>';
  }
  return '<div class="form-group"><label for="phone">手机号</label><input class="field" id="phone" inputmode="tel" value="138 0000 1234" required></div>' +
    '<div class="form-group"><label for="code">短信验证码</label><input class="field" id="code" inputmode="numeric" value="1024" required></div>';
}

function renderAuth() {
  return '<div class="page inner-page tech-app app-auth">' +
    prototypeNotice() + header('auth') +
    '<main class="auth-shell">' +
      '<section class="auth-story">' +
        '<span class="pill" style="background:#294239;color:#d9eee5">已购学员入口</span>' +
        '<h1>回来继续<br>你的AI实践。</h1>' +
        '<p>直播学员通过运营开课后，可使用已验证手机号或邮箱直接看到课程。手机号不是必填，但推荐绑定用于安全验证。</p>' +
      '</section>' +
      '<section class="auth-form-wrap"><div class="form-card">' +
        '<div class="eyebrow">WELCOME BACK</div><h2>登录AI实战学院</h2><p class="muted">原型会模拟登录成功，不发送验证码。</p>' +
        '<div class="auth-tabs">' +
          '<button class="auth-tab ' + (state.authMode === 'phone' ? 'active' : '') + '" data-auth-mode="phone">手机号</button>' +
          '<button class="auth-tab ' + (state.authMode === 'email' ? 'active' : '') + '" data-auth-mode="email">邮箱</button>' +
          '<button class="auth-tab ' + (state.authMode === 'google' ? 'active' : '') + '" data-auth-mode="google">Google</button>' +
        '</div>' +
        '<form id="auth-form">' + authFields() +
          (state.authMode !== 'google' ? '<label class="check-row"><input type="checkbox" checked><span>我已阅读并同意用户协议与隐私政策</span></label><button class="btn btn-brand" type="submit" style="width:100%;margin-top:20px">模拟登录</button>' : '') +
        '</form>' +
      '</div></section>' +
    '</main>' +
  '</div>';
}

function renderCheckout() {
  return '<div class="page inner-page tech-app app-checkout">' +
    prototypeNotice() + header('course') +
    '<main class="container checkout-grid">' +
      '<section class="card checkout-main">' +
        '<div class="breadcrumb"><button data-nav="course">课程详情</button> / 确认订单</div>' +
        '<h1 style="font-size:34px">确认订单</h1>' +
        '<div class="order-course" style="margin:28px 0"><div class="order-thumb"></div><div><strong>企业AI智能体实战课：WorkBuddy与Codex</strong><p class="muted" style="margin:8px 0 0">8节课程 · 约20小时 · 永久观看</p></div></div>' +
        '<h3>选择支付方式</h3>' +
        '<div class="segmented" style="max-width:420px;grid-template-columns:1fr 1fr">' +
          '<button class="segment ' + (state.payment === 'wechat' ? 'active' : '') + '" data-payment="wechat">微信支付</button>' +
          '<button class="segment ' + (state.payment === 'alipay' ? 'active' : '') + '" data-payment="alipay">支付宝</button>' +
        '</div>' +
        '<div class="success-box" style="margin-top:24px">此页面只模拟支付流程。正式系统必须以服务端支付回调为准。</div>' +
      '</section>' +
      '<aside class="card checkout-summary">' +
        '<h3>订单摘要</h3>' +
        '<div class="summary-line"><span>课程价格</span><strong>¥239.00</strong></div>' +
        '<div class="summary-line"><span>优惠</span><strong>¥0.00</strong></div>' +
        '<div class="summary-total"><span>应付</span><span>¥239.00</span></div>' +
        '<button class="btn btn-brand" style="width:100%;margin-top:24px" data-action="pay">模拟支付并开通</button>' +
        '<button class="btn btn-ghost btn-sm" style="width:100%;margin-top:8px" data-nav="course">返回课程</button>' +
      '</aside>' +
    '</main>' +
  '</div>';
}

function renderLearning() {
  return '<div class="page inner-page tech-app app-learning">' +
    prototypeNotice() + header('learning') +
    '<main>' +
      '<section class="learning-hero"><div class="container learning-hero-grid"><div><span class="pill" style="background:#29473c;color:#dff3ea">我的学习</span><h1>欢迎回来，继续你的AI项目</h1><p>上次学习：经营数据分析与汇报PPT生成</p></div><div class="progress-ring" aria-label="课程进度36%"></div></div></section>' +
      '<section class="section-tight"><div class="container">' +
        '<div class="admin-title"><div><h2>我的课程</h2><p class="muted">1门已开通课程 · 购买后永久观看</p></div><button class="btn btn-secondary btn-sm" data-nav="course">浏览课程</button></div>' +
        '<article class="card learning-course">' +
          '<div class="learning-poster">企业AI智能体实战课<br>WorkBuddy与Codex</div>' +
          '<div><span class="pill success">学习中</span><h2 style="margin:16px 0 8px">企业AI智能体实战课：WorkBuddy与Codex</h2><p class="muted">已观看 3 / 8节 · 当前：第3节</p><div class="bar" style="margin:22px 0 10px"><span></span></div><div style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap"><small class="muted">观看进度36% · 实践待办1/2</small><button class="btn btn-brand" data-action="continue-learning">继续学习 →</button></div></div>' +
        '</article>' +
      '</div></section>' +
    '</main>' + footer() +
  '</div>';
}

function renderPlayer() {
  const currentTitle = state.previewMode ? '20分钟体验课：用AI完成一次真实办公任务' : lessons[state.lesson];
  const totalSeconds = state.previewMode ? 1200 : 8880;
  const totalLabel = state.previewMode ? '00:20:00' : '02:28:00';
  const lessonItems = lessons.map(function (lesson, index) {
    const active = !state.previewMode && index === state.lesson;
    const done = !state.previewMode && index < 2;
    return '<button class="player-lesson ' + (active ? 'active ' : '') + (done ? 'done' : '') + '" data-lesson="' + index + '">' +
      '<span class="lesson-check">' + (done ? '✓' : String(index + 1)) + '</span>' +
      '<span><strong style="display:block;font-size:12px;line-height:1.45">' + lesson + '</strong><small style="color:#73817b">' + (active ? '正在学习' : '约2小时') + '</small></span>' +
    '</button>';
  }).join('');

  const todoItems = state.todos.map(function (todo) {
    return '<label class="todo-item ' + (todo.done ? 'done' : '') + '"><input type="checkbox" data-todo="' + todo.id + '" ' + (todo.done ? 'checked' : '') + '><span>' + escapeHtml(todo.text) + '</span></label>';
  }).join('');

  return '<div class="player-page tech-app">' +
    '<header class="player-header"><button data-nav="' + (state.previewMode ? 'course' : 'learning') + '">← ' + (state.previewMode ? '返回课程详情' : '返回我的课程') + '</button><strong>' + currentTitle + '</strong><div class="player-header-actions"><button class="utility-button theme-toggle" data-action="theme-toggle" aria-label="切换深浅色主题" title="切换深浅色"><span aria-hidden="true">' + (state.theme === 'dark' ? '☼' : '◐') + '</span></button><span class="pill">模拟播放器</span></div></header>' +
    '<main class="player-layout">' +
      '<section class="video-column">' +
        '<div class="fake-video">' +
          '<div class="video-grid-lines"></div>' +
          '<button class="play-button" data-action="toggle-play" aria-label="' + (state.playing ? '暂停' : '播放') + '">' + (state.playing ? 'Ⅱ' : '▶') + '</button>' +
          '<div class="watermark">138****1234 · U1024</div>' +
          '<div class="video-controls">' +
            '<div class="video-progress"><span data-player-progress style="width:' + state.progress + '%"></span></div>' +
            '<div class="control-row"><span data-player-time>' + formatTime(state.progress, totalSeconds) + ' / ' + totalLabel + '</span><div class="control-actions"><button data-action="speed">' + state.speed + '</button><button data-action="subtitle">字幕 ' + (state.subtitle ? '开' : '关') + '</button><button data-action="toast" data-message="原型已模拟全屏操作">全屏</button></div></div>' +
          '</div>' +
        '</div>' +
        '<div class="player-info"><span class="pill success">' + (state.previewMode ? '20分钟体验课' : '第' + (state.lesson + 1) + '节') + '</span><h1>' + currentTitle + '</h1><p style="color:#98a69f">' + (state.previewMode ? '体验课目标：用一个小案例感受AI进入真实工作的完整过程。' : '本课目标：跟随案例完成一项可迁移到真实工作中的AI实践。播放90%仅标记为已观看。') + '</p>' +
          '<div class="practice-card"><h3>我的实践计划</h3><p style="color:#8d9b95">仅自己可见，不计入课程观看进度。</p><div class="form-group"><label for="goal">简短实践目标</label><input class="field" id="goal" value="' + escapeHtml(state.practiceGoal) + '"></div><form id="todo-form" class="practice-input-row"><input class="field" id="todo-input" placeholder="添加一项自己的待办" required><button class="btn btn-accent" type="submit">添加</button></form><div class="todo-list">' + todoItems + '</div><div style="margin-top:16px"><button class="btn btn-secondary btn-sm" data-action="save-goal">保存实践目标</button><button class="btn btn-ghost btn-sm" data-action="toast" data-message="飞书课件将在新窗口打开，权限由飞书管理">打开飞书课件 ↗</button></div></div>' +
        '</div>' +
      '</section>' +
      '<aside class="lesson-sidebar"><div class="sidebar-head"><strong>课程目录</strong><p>' + (state.previewMode ? '8节正式课 · 体验后可购买' : '8节 · 已观看2节') + '</p></div><div class="player-lessons">' + lessonItems + '</div></aside>' +
    '</main>' +
  '</div>';
}

function renderEnterprise() {
  return '<div class="page inner-page public-page tech-public-page enterprise-public-page">' +
    prototypeNotice() + header('enterprise') +
    '<main>' +
      '<section class="enterprise-hero"><div class="tech-ambient" aria-hidden="true"><i></i><i></i><i></i></div><div class="container enterprise-hero-grid"><div class="enterprise-hero-copy" data-reveal><div class="hero-status"><i></i><span>ENTERPRISE AI TRAINING</span><small>ONLINE</small></div><h1>' + t('让团队学到的AI，<br>能够回到业务现场', 'Bring AI capability<br>back to real operations') + '</h1><p>' + t('围绕企业角色、真实任务与安全边界设计培训。从AI通识到WorkBuddy与Codex场景实践，让非技术团队知道AI能做什么、怎么做，以及如何复核结果。', 'Design training around roles, real tasks and safe boundaries. Move from AI literacy to WorkBuddy and Codex practice, with clear methods for human review.') + '</p><div class="hero-actions"><button class="btn btn-accent" data-action="scroll-lead">' + t('提交培训需求', 'Submit training brief') + '</button><button class="btn btn-dark-ghost" data-nav="course">' + t('查看标准课程', 'View standard course') + '</button></div></div><aside class="enterprise-brief" data-reveal><div class="brief-head"><span>TRAINING PROTOCOL</span><small>01 / 03</small></div><div class="brief-visual" aria-hidden="true"><span>ROLE</span><i></i><span>SCENE</span><i></i><strong>OUTPUT</strong></div><strong>' + t('从业务问题开始', 'Start with the business problem') + '</strong><p>' + t('先明确团队希望改善的工作任务，再选择工具、案例与练习方式。', 'Define the work to improve first, then select tools, cases and practice.') + '</p><div class="brief-tabs"><span class="active">' + t('真实任务', 'REAL TASKS') + '</span><span>' + t('过程复核', 'REVIEW') + '</span><span>' + t('课后回放', 'REPLAY') + '</span></div></aside></div></section>' +
      '<section class="training-scope" data-reveal><div class="container"><div class="section-heading horizontal"><div><span class="section-kicker">01 / ' + t('培训内容', 'TRAINING MODULES') + '</span><h2>' + t('按团队阶段组合训练内容', 'Combine modules around your team stage') + '</h2></div><p>' + t('以下是可讨论的培训方向，不代表未经沟通即可直接交付的固定承诺。', 'These are potential directions for discussion, not fixed delivery commitments without scoping.') + '</p></div><div class="scope-rows">' +
        '<article><span>01</span><div><h3>' + t('AI通识与企业智能体认知', 'AI literacy and enterprise agent foundations') + '</h3><p>' + t('帮助团队理解AI、Agent与日常工作的关系，建立共同语言。', 'Build a shared understanding of AI, agents and everyday work.') + '</p></div><small>' + t('适合全员起步', 'TEAM FOUNDATION') + '</small></article>' +
        '<article><span>02</span><div><h3>' + t('WorkBuddy办公场景实践', 'WorkBuddy workplace scenarios') + '</h3><p>' + t('围绕会议整理、经营分析、汇报PPT、知识库与新人交接展开练习。', 'Practice meetings, analysis, presentations, knowledge and onboarding.') + '</p></div><small>' + t('适合业务团队', 'BUSINESS TEAMS') + '</small></article>' +
        '<article><span>03</span><div><h3>' + t('Codex项目与内容自动化', 'Codex projects and content automation') + '</h3><p>' + t('通过桌面宠物、资讯日报与文案助手理解项目构建过程。', 'Understand project delivery through desktop pet, digest and writing assistant projects.') + '</p></div><small>' + t('适合进阶实践', 'ADVANCED PRACTICE') + '</small></article>' +
        '<article><span>04</span><div><h3>' + t('AI安全与人工复核', 'AI safety and human review') + '</h3><p>' + t('识别数据边界、结果风险与必须保留人工判断的关键环节。', 'Identify data boundaries, output risks and where human judgement must remain.') + '</p></div><small>' + t('贯穿全部培训', 'ALL MODULES') + '</small></article>' +
      '</div></div></section>' +
      '<section class="enterprise-delivery" data-reveal><div class="container"><div class="section-heading"><span class="section-kicker">02 / ' + t('合作方式', 'DELIVERY FLOW') + '</span><h2>' + t('先理解需求，再确认适合的培训方式', 'Understand the need before defining the training') + '</h2></div><div class="delivery-steps">' +
        processStep('01', t('提交需求', 'Submit brief'), t('说明团队情况、培训对象和当前问题。', 'Describe the team, audience and current challenge.')) +
        processStep('02', t('线下沟通', 'Scope offline'), t('确认目标、参与人员、案例方向与交付方式。', 'Confirm goals, participants, cases and delivery.')) +
        processStep('03', t('方案与签约', 'Plan and agree'), t('线下完成培训方案、报价与企业签约。', 'Complete the plan, pricing and agreement offline.')) +
        processStep('04', t('培训与回放', 'Train and replay'), t('完成培训后，按手机号或邮箱批量开通课程。', 'Bulk-enable replay by phone or email after training.')) +
      '</div></div></section>' +
      '<section class="enterprise-note"><div class="container"><span>' + t('平台边界', 'PLATFORM SCOPE') + '</span><p>' + t('第一版支持按名单批量开课与按批次撤销，不建设企业组织、部门、席位和企业管理员体系。', 'V1 supports bulk enrolment and batch revocation, without organisation, department, seat or enterprise-admin structures.') + '</p></div></section>' +
      '<section class="home-lead-section enterprise-lead" id="lead-section" data-reveal><div class="container lead-cta-layout"><div class="lead-cta-copy"><span class="section-kicker light">03 / START A CONVERSATION</span><h2>' + t('告诉我们团队<br>希望解决的问题', 'Tell us what your team<br>needs to solve') + '</h2><p>' + t('不需要先整理完整需求。提交四项基本信息后，再在线下确认培训范围与合作方式。', 'You do not need a complete brief. Share four essentials, then scope training and collaboration offline.') + '</p><ul><li>' + t('企业信息仅用于本次咨询跟进', 'Company details used only for this enquiry') + '</li><li>' + t('不发送课程营销短信', 'No promotional course messages') + '</li><li>' + t('平台仅提供轻量线索跟进', 'The platform keeps lightweight lead tracking') + '</li></ul></div>' + renderLeadForm('enterprise') + '</div></section>' +
    '</main>' + footer() +
  '</div>';
}

function processStep(no, title, copy) {
  return '<div class="process-step"><div class="step-no">' + no + '</div><div><h3 style="margin:0 0 7px">' + title + '</h3><p class="muted" style="margin:0;line-height:1.6">' + copy + '</p></div></div>';
}

function renderLeadAdmin() {
  return '<div class="admin-title"><div><h1>企业咨询线索</h1><p class="muted">轻量跟进，不建设完整CRM</p></div><button class="btn btn-secondary btn-sm" data-action="toast" data-message="已模拟导出CSV">导出CSV</button></div>' +
    '<div class="card table-card"><div class="table-tools"><input class="field" style="max-width:260px;min-height:38px" placeholder="搜索企业或联系人"><button class="btn btn-secondary btn-sm">全部状态</button><button class="btn btn-secondary btn-sm">逾期跟进</button></div><table class="data-table"><thead><tr><th>企业</th><th>联系人</th><th>需求</th><th>状态</th><th>负责人</th><th>下次跟进</th><th></th></tr></thead><tbody>' +
      (state.leadSubmitted ? '<tr><td>示例科技有限公司</td><td>张先生<br><small class="muted">138****1234</small></td><td>企业AI通识与经营汇报</td><td><span class="pill ' + (state.leadFollowing ? 'blue' : 'warning') + '">' + (state.leadFollowing ? '跟进中' : '待联系') + '</span></td><td>' + (state.leadFollowing ? '运营A' : '未分配') + '</td><td>' + (state.leadFollowing ? '明天 10:00' : '—') + '</td><td><button class="btn btn-secondary btn-sm" data-action="' + (state.leadFollowing ? 'toast' : 'lead-follow') + '" data-message="已打开模拟跟进记录">' + (state.leadFollowing ? '查看' : '开始跟进') + '</button></td></tr>' : '') +
      '<tr><td>启明零售</td><td>李女士<br><small class="muted">139****6677</small></td><td>30人团队AI实战</td><td><span class="pill blue">跟进中</span></td><td>运营A</td><td>明天 10:00</td><td><button class="btn btn-secondary btn-sm" data-action="toast" data-message="已打开模拟跟进记录">查看</button></td></tr>' +
      '<tr><td>远帆咨询</td><td>周先生<br><small class="muted">zhou@***.com</small></td><td>管理层AI通识</td><td><span class="pill success">已成交</span></td><td>运营B</td><td>—</td><td><button class="btn btn-secondary btn-sm" data-action="toast" data-message="已打开模拟线索详情">查看</button></td></tr>' +
    '</tbody></table></div>';
}

function batchResult() {
  if (state.batchStatus === 'draft') {
    return '<div class="success-box" style="background:#f4f6ff;border-color:#dbe1ff;color:#3d4a7a">选择课程并预览名单后，这里会显示有效、待认领、重复和冲突结果。</div>';
  }
  const title = state.batchStatus === 'preview' ? '预览完成，尚未执行' : state.batchStatus === 'executed' ? '批次已模拟执行' : '批次已模拟撤销';
  return '<h3>' + title + '</h3><div class="preview-summary"><div class="preview-stat"><strong>12</strong><span class="muted">直接开通</span></div><div class="preview-stat"><strong>6</strong><span class="muted">待认领</span></div><div class="preview-stat"><strong>2</strong><span class="muted">重复授权</span></div><div class="preview-stat"><strong>1</strong><span class="muted">身份冲突</span></div></div><p class="muted" style="font-size:12px;margin-top:16px">同一批名单获得相同课程集合。冲突记录不会自动合并账号。</p>';
}

function renderBatchAdmin() {
  return '<div class="admin-title"><div><h1>批量开课</h1><p class="muted">选择课程 → 预览名单 → 幂等执行 → 可按批次撤销</p></div><span class="pill blue">模拟批次 B-20260801-01</span></div>' +
    '<div class="batch-layout"><section class="card batch-card"><h3>1. 选择课程</h3><div class="course-select-list"><label class="course-select"><input type="checkbox" checked><span><strong>企业AI智能体实战课：WorkBuddy与Codex</strong><small class="muted" style="display:block;margin-top:5px">8节 · ¥239</small></span></label><label class="course-select"><input type="checkbox"><span><strong>AI通识体验课</strong><small class="muted" style="display:block;margin-top:5px">免费 · 示例课程</small></span></label></div><h3 style="margin-top:26px">2. 学员名单</h3><textarea class="field" aria-label="模拟导入名单" style="min-height:150px">13800001234, learner-a@example.com\n13900005678,\n, learner-b@example.com\n13800001234, conflict@example.com</textarea><p class="muted" style="font-size:12px">每行至少一个手机号或邮箱。原型不读取真实文件。</p><div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn btn-brand" data-action="batch-preview">预览名单</button>' +
      (state.batchStatus === 'preview' ? '<button class="btn btn-primary" data-action="batch-execute">确认并模拟开课</button>' : '') +
      (state.batchStatus === 'executed' ? '<button class="btn btn-danger" data-action="batch-revoke">按批次撤销</button>' : '') +
    '</div></section><aside class="card batch-card"><h3>3. 处理结果</h3>' + batchResult() + '</aside></div>';
}

function renderAdmin() {
  const content = state.adminTab === 'batch' ? renderBatchAdmin() : renderLeadAdmin();
  return '<div class="admin-page tech-app"><div class="admin-shell">' +
    '<aside class="admin-sidebar">' + brandButton('') + '<nav class="admin-nav"><button data-admin-tab="leads" class="' + (state.adminTab === 'leads' ? 'active' : '') + '">企业线索</button><button data-admin-tab="batch" class="' + (state.adminTab === 'batch' ? 'active' : '') + '">批量开课</button><button data-action="toast" data-message="课程管理不在本轮交互重点">课程管理</button><button data-action="toast" data-message="订单与退款使用模拟数据">订单退款</button><button data-nav="home">返回官网</button></nav></aside>' +
    '<main class="admin-main"><header class="admin-topbar"><span><strong>运营工作台</strong> <small class="muted">/ 原型</small></span><div class="admin-topbar-actions"><button class="utility-button theme-toggle" data-action="theme-toggle" aria-label="切换深浅色主题" title="切换深浅色"><span aria-hidden="true">' + (state.theme === 'dark' ? '☼' : '◐') + '</span></button><span class="pill">普通运营员 · 模拟</span></div></header><div class="admin-content">' + content + '</div></main>' +
  '</div></div>';
}

function render() {
  stopPlayTimer();
  applyPreferences();
  let html = '';
  if (state.screen === 'course') html = renderCourse();
  else if (state.screen === 'auth') html = renderAuth();
  else if (state.screen === 'checkout') html = renderCheckout();
  else if (state.screen === 'learning') html = renderLearning();
  else if (state.screen === 'player') html = renderPlayer();
  else if (state.screen === 'enterprise') html = renderEnterprise();
  else if (state.screen === 'admin') html = renderAdmin();
  else html = renderHome();
  app.innerHTML = html;
  bindForms();
  bindPublicMotion();
  if (state.playing) startPlayTimer();
}

function bindPublicMotion() {
  if (revealObserver) revealObserver.disconnect();
  const page = document.querySelector('.public-page');
  if (!page) return;

  const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const revealItems = page.querySelectorAll('[data-reveal]');
  if (reducedMotion || !('IntersectionObserver' in window)) {
    revealItems.forEach(function (item) { item.classList.add('is-visible'); });
  } else {
    revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        revealObserver.unobserve(entry.target);
      });
    }, { threshold: 0.14, rootMargin: '0px 0px -6% 0px' });
    revealItems.forEach(function (item) { revealObserver.observe(item); });
  }

  const reactiveHero = page.querySelector('.hero, .enterprise-hero, .course-page-hero');
  if (reactiveHero && !reducedMotion) {
    reactiveHero.onpointermove = function (event) {
      const bounds = reactiveHero.getBoundingClientRect();
      reactiveHero.style.setProperty('--pointer-x', ((event.clientX - bounds.left) / bounds.width * 100).toFixed(1) + '%');
      reactiveHero.style.setProperty('--pointer-y', ((event.clientY - bounds.top) / bounds.height * 100).toFixed(1) + '%');
    };
  }
}

function showToast(message) {
  const old = document.querySelector('.toast');
  if (old) old.remove();
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  document.body.appendChild(toast);
  window.setTimeout(function () {
    toast.remove();
  }, 2600);
}

function bindForms() {
  const authForm = document.getElementById('auth-form');
  if (authForm) {
    authForm.addEventListener('submit', function (event) {
      event.preventDefault();
      showToast('模拟登录成功，正在进入我的课程');
      window.setTimeout(function () { go('learning'); }, 450);
    });
  }

  const leadForm = document.getElementById('lead-form');
  if (leadForm) {
    leadForm.addEventListener('submit', function (event) {
      event.preventDefault();
      const privacy = document.getElementById('privacy-check');
      const error = document.getElementById('lead-error');
      if (!leadForm.checkValidity()) {
        leadForm.reportValidity();
        return;
      }
      if (!privacy.checked) {
        error.hidden = false;
        error.textContent = t('请先同意隐私政策。', 'Please agree to the privacy policy.');
        return;
      }
      state.leadSubmitted = true;
      render();
    });
  }

  const todoForm = document.getElementById('todo-form');
  if (todoForm) {
    todoForm.addEventListener('submit', function (event) {
      event.preventDefault();
      const input = document.getElementById('todo-input');
      if (!input.value.trim()) return;
      state.todos.push({ id: Date.now(), text: input.value.trim(), done: false });
      render();
    });
  }
}

app.addEventListener('click', function (event) {
  const homeSection = event.target.closest('[data-home-section]');
  if (homeSection) {
    const sectionId = homeSection.dataset.homeSection;
    if (state.screen !== 'home') {
      state.screen = 'home';
      updateUrl();
      render();
    }
    window.requestAnimationFrame(function () {
      const target = document.getElementById(sectionId);
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    return;
  }

  const nav = event.target.closest('[data-nav]');
  if (nav) {
    go(nav.dataset.nav);
    return;
  }

  const authMode = event.target.closest('[data-auth-mode]');
  if (authMode) {
    state.authMode = authMode.dataset.authMode;
    render();
    return;
  }

  const payment = event.target.closest('[data-payment]');
  if (payment) {
    state.payment = payment.dataset.payment;
    render();
    return;
  }

  const adminTab = event.target.closest('[data-admin-tab]');
  if (adminTab) {
    state.adminTab = adminTab.dataset.adminTab;
    render();
    return;
  }

  const lesson = event.target.closest('[data-lesson]');
  if (lesson) {
    state.previewMode = false;
    state.lesson = Number(lesson.dataset.lesson);
    state.progress = state.lesson < 2 ? 100 : 34;
    state.playing = false;
    render();
    return;
  }

  const action = event.target.closest('[data-action]');
  if (!action) return;

  if (action.dataset.action === 'variant-prev') cycleVariant(-1);
  else if (action.dataset.action === 'variant-next') cycleVariant(1);
  else if (action.dataset.action === 'theme-toggle') {
    state.theme = state.theme === 'dark' ? 'light' : 'dark';
    writePreference('ai-course-theme', state.theme);
    render();
  } else if (action.dataset.action === 'lang-toggle') {
    state.lang = state.lang === 'zh' ? 'en' : 'zh';
    writePreference('ai-course-lang', state.lang);
    render();
  }
  else if (action.dataset.action === 'preview-course') {
    state.previewMode = true;
    state.lesson = 0;
    state.progress = 0;
    go('player');
  } else if (action.dataset.action === 'pay') {
    showToast('模拟支付成功，课程权限已开通');
    window.setTimeout(function () { go('learning'); }, 520);
  } else if (action.dataset.action === 'continue-learning') {
    state.previewMode = false;
    state.lesson = 2;
    state.progress = 34;
    go('player');
  } else if (action.dataset.action === 'toggle-play') {
    state.playing = !state.playing;
    render();
  } else if (action.dataset.action === 'subtitle') {
    state.subtitle = !state.subtitle;
    render();
  } else if (action.dataset.action === 'speed') {
    const speeds = ['1.0x', '1.25x', '1.5x', '2.0x'];
    state.speed = speeds[(speeds.indexOf(state.speed) + 1) % speeds.length];
    render();
  } else if (action.dataset.action === 'save-goal') {
    const goal = document.getElementById('goal');
    state.practiceGoal = goal ? goal.value : state.practiceGoal;
    showToast('实践目标已保存在原型内存中');
  } else if (action.dataset.action === 'scroll-lead') {
    document.getElementById('lead-section').scrollIntoView({ behavior: 'smooth' });
  } else if (action.dataset.action === 'lead-follow') {
    state.leadFollowing = true;
    render();
    showToast('线索已模拟进入跟进中，并分配给运营A');
  } else if (action.dataset.action === 'batch-preview') {
    state.batchStatus = 'preview';
    render();
  } else if (action.dataset.action === 'batch-execute') {
    state.batchStatus = 'executed';
    render();
    showToast('模拟批量开课完成：12直接开通，6待认领');
  } else if (action.dataset.action === 'batch-revoke') {
    const confirmed = window.confirm('模拟撤销当前批次？只撤销该批次产生的授权，不影响网站购买或其他来源。');
    if (confirmed) {
      state.batchStatus = 'revoked';
      render();
      showToast('当前批次已模拟撤销');
    }
  } else if (action.dataset.action === 'toast') {
    showToast(action.dataset.message || '模拟操作完成');
  }
});

app.addEventListener('change', function (event) {
  const todoId = event.target.dataset.todo;
  if (todoId) {
    const todo = state.todos.find(function (item) { return String(item.id) === String(todoId); });
    if (todo) todo.done = event.target.checked;
    render();
  }
});

window.addEventListener('keydown', function (event) {
  if (state.screen !== 'home') return;
  const tag = document.activeElement ? document.activeElement.tagName : '';
  const editable = document.activeElement && document.activeElement.isContentEditable;
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(tag) || editable) return;
  if (event.key === 'ArrowLeft') cycleVariant(-1);
  if (event.key === 'ArrowRight') cycleVariant(1);
});

window.addEventListener('popstate', function () {
  const params = new URLSearchParams(window.location.search);
  state.variant = variants[params.get('variant')] ? params.get('variant') : 'A';
  state.screen = params.get('screen') || 'home';
  render();
});

render();
