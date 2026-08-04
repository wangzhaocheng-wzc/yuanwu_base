"use client";

import Link from "next/link";
import { useState } from "react";
import { ThemeLocaleControls, usePresentation } from "./presentation-provider";

export default function SiteHeader() {
  const { copy } = usePresentation();
  const [menuOpen, setMenuOpen] = useState(false);
  const closeMenu = () => setMenuOpen(false);
  return (
    <header className="site-header">
      <Link className="brand" href="/" aria-label={copy.navHome} onClick={closeMenu}>
        <span className="brand-mark">AI</span>
        <span><strong>{copy.brand}</strong><small>{copy.system}</small></span>
      </Link>
      <div className="header-actions">
        <nav id="site-navigation" className={menuOpen ? "is-open" : ""} aria-label={copy.navMenuLabel}>
          <Link href="/courses" onClick={closeMenu}>{copy.navCourses}</Link>
          <Link href="/learning" onClick={closeMenu}>{copy.navLearning}</Link>
          <Link href="/login" onClick={closeMenu}>{copy.navLogin}</Link>
        </nav>
        <button
          type="button"
          className="mobile-menu-toggle"
          aria-controls="site-navigation"
          aria-expanded={menuOpen}
          aria-label={menuOpen ? copy.navMenuClose : copy.navMenuOpen}
          onClick={() => setMenuOpen((current) => !current)}
        >
          <span className="menu-icon" aria-hidden="true"><i /><i /><i /></span>
        </button>
        <ThemeLocaleControls />
      </div>
    </header>
  );
}
