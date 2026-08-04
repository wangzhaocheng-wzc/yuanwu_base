export const dictionaries = {
  zh: {
    brand: "AI实战学院",
    system: "企业AI能力训练系统",
    navHome: "首页",
    navCourses: "课程",
    navLearning: "我的学习",
    navLogin: "学员登录",
    navMenuOpen: "打开导航",
    navMenuClose: "关闭导航",
    navMenuLabel: "主导航",
    themeLight: "浅色",
    themeDark: "深色",
    language: "EN",
    loading: "正在连接课程服务…",
    retry: "重新加载",
    loginRequired: "登录后查看已开通课程",
  },
  en: {
    brand: "AI Practice Academy",
    system: "Enterprise AI Capability System",
    navHome: "Home",
    navCourses: "Courses",
    navLearning: "My Learning",
    navLogin: "Sign in",
    navMenuOpen: "Open navigation",
    navMenuClose: "Close navigation",
    navMenuLabel: "Primary navigation",
    themeLight: "Light",
    themeDark: "Dark",
    language: "中文",
    loading: "Connecting to the course service…",
    retry: "Try again",
    loginRequired: "Sign in to view your courses",
  },
};

export function getDictionary(locale) {
  return dictionaries[locale] || dictionaries.zh;
}
