import "./globals.css";
import { PresentationProvider } from "./presentation-provider";

export const metadata = { title: "AI实战学院", description: "企业AI培训与课程回放平台" };

const preferenceScript = `
(function(){try{var value=JSON.parse(localStorage.getItem('yuanwu.presentation:v1')||'{}');var theme=value.theme==='light'?'light':'dark';document.documentElement.dataset.theme=theme;document.documentElement.lang=value.locale==='en'?'en':'zh-CN';}catch(e){document.documentElement.dataset.theme='dark';}})();
`;

export default function RootLayout({ children }) {
  return <html lang="zh-CN" data-theme="dark" suppressHydrationWarning><head><script dangerouslySetInnerHTML={{ __html: preferenceScript }} /></head><body><PresentationProvider>{children}</PresentationProvider></body></html>;
}
