"use client";

import Link from "next/link";
import { ThemeLocaleControls, usePresentation } from "./presentation-provider";

export default function SiteHeader() {
  const { copy } = usePresentation();
  return (
    <header className="site-header">
      <Link className="brand" href="/" aria-label={copy.navHome}>
        <span className="brand-mark">AI</span>
        <span><strong>{copy.brand}</strong><small>{copy.system}</small></span>
      </Link>
      <nav aria-label="Primary navigation">
        <Link href="/courses">{copy.navCourses}</Link>
        <Link href="/learning">{copy.navLearning}</Link>
        <Link href="/login">{copy.navLogin}</Link>
      </nav>
      <ThemeLocaleControls />
    </header>
  );
}

