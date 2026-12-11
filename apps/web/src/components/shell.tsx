"use client";

import {
  BadgeCheck,
  Database,
  FileSearch,
  FolderKanban,
  LayoutDashboard,
  Moon,
  Scale,
  Sun,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useSyncExternalStore } from "react";

const links = [
  ["/", "Overview", LayoutDashboard],
  ["/projects", "Project explorer", FolderKanban],
  ["/verify", "Verify retirement", BadgeCheck],
  ["/ratings", "Rating preview", Scale],
  ["/audit-evidence", "Audit evidence", FileSearch],
  ["/data-sources", "Data sources", Database],
  ["/methodology", "Methodology", FileSearch],
] as const;

const subscribeTheme = (callback: () => void) => {
  window.addEventListener("carbonledger-theme-change", callback);
  return () =>
    window.removeEventListener("carbonledger-theme-change", callback);
};
const getTheme = () => localStorage.getItem("carbonledger-theme") === "light";
const getServerTheme = () => false;

export function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const light = useSyncExternalStore(subscribeTheme, getTheme, getServerTheme);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", !light);
  }, [light]);
  function toggleTheme() {
    const nextLight = !light;
    localStorage.setItem("carbonledger-theme", nextLight ? "light" : "dark");
    window.dispatchEvent(new Event("carbonledger-theme-change"));
  }
  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Main navigation">
        <Link className="brand" href="/">
          <span className="brand-mark" aria-hidden="true">
            ⌁
          </span>
          CarbonLedger
        </Link>
        <div className="nav-caption">WORKSPACE</div>
        <nav className="nav-list">
          {links.map(([href, label, Icon]) => (
            <Link
              key={href}
              className={`nav-link ${path === href ? "active" : ""}`}
              href={href}
            >
              <Icon className="nav-icon" aria-hidden="true" size={16} />
              <span>{label}</span>
            </Link>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="snapshot-mini">
            <small>ACTIVE DATASET</small>
            <strong>BERKELEY · V2026-10</strong>
          </div>
        </div>
      </aside>
      <main className="main-wrap">
        <header className="topbar">
          <div>
            <span className="crumb">Workspace</span>
            <span aria-hidden="true"> / </span>
            <span>
              {links.find(([href]) => href === path)?.[1] ?? "Project dossier"}
            </span>
          </div>
          <div className="top-actions">
            <span>
              <i className="live-dot" />
              Snapshot active
            </span>
            <button
              type="button"
              className="theme-button"
              onClick={toggleTheme}
              aria-label={`Switch to ${light ? "dark" : "light"} mode`}
              aria-pressed={light}
            >
              {light ? <Moon size={15} /> : <Sun size={15} />}
              <span>{light ? "Light" : "Dark"}</span>
            </button>
          </div>
        </header>
        {children}
      </main>
    </div>
  );
}
