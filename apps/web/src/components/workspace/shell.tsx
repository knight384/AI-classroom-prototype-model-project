"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useRef, useState, type ReactNode } from "react";

import { LogoutForm } from "@/components/auth-form";

export type Theme = "system" | "light" | "dark";

const sections = [
  { label: "Learn", links: [
    { href: "/dashboard", label: "Dashboard", icon: "▦" },
    { href: "/classroom", label: "Classroom", icon: "◫" },
    { href: "/tutor", label: "Ask Anything", icon: "?" },
    { href: "/visuals", label: "Visual learning", icon: "V" },
  ] },
  { label: "Study", links: [
    { href: "/study", label: "Study materials", icon: "▤" },
    { href: "/notes", label: "Study notes", icon: "≡" },
    { href: "/flashcards", label: "Flashcards", icon: "▱" },
  ] },
  { label: "Exam preparation", links: [
    { href: "/exams", label: "Goals and planner", icon: "▣" },
    { href: "/exams/mock", label: "Timed mock exams", icon: "T" },
  ] },
  { label: "My progress", links: [
    { href: "/history", label: "History", icon: "◷" },
    { href: "/memory", label: "Memory", icon: "◈" },
    { href: "/account", label: "Account", icon: "◎" },
  ] },
];

export function WorkspaceShell({ children, initialTheme }: { children: ReactNode; initialTheme: Theme }) {
  const path = usePathname();
  const drawer = useRef<HTMLDialogElement>(null);
  const drawerTrigger = useRef<HTMLButtonElement>(null);
  const [collapsed, setCollapsed] = useState(false);
  const [theme, setTheme] = useState(initialTheme);

  const links = sections.flatMap((section) => section.links);
  const current = links.find(({ href }) => path === href)
    ?? links.find(({ href }) => path.startsWith(href + "/"));

  function navigation(mobile = false) {
    return (
      <nav aria-label={mobile ? "Mobile workspace" : "Workspace"} className="workspace-nav grid gap-1">
        {sections.map((section) => <div key={section.label} role="group" aria-label={section.label} className="grid gap-1">
          <span aria-hidden="true" className="nav-label px-3 pt-2 text-xs font-semibold text-muted-foreground">{section.label}</span>
          {section.links.map(({ href, label, icon }) => (
          <Link key={href} href={href} aria-label={label} title={label}
            aria-current={current?.href === href ? "page" : undefined}
            onClick={() => { if (mobile) drawer.current?.close(); }}>
            <span aria-hidden="true" className="text-lg">{icon}</span><span className="nav-label">{label}</span>
          </Link>
          ))}
        </div>)}
      </nav>
    );
  }

  function selectTheme(next: Theme) {
    setTheme(next);
    if (next === "system") delete document.documentElement.dataset.theme;
    else document.documentElement.dataset.theme = next;
    document.cookie = "classroom-theme=" + next + "; Path=/; Max-Age=31536000; SameSite=Lax" +
      (location.protocol === "https:" ? "; Secure" : "");
  }

  return (
    <div className="workspace" data-collapsed={collapsed}>
      <a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:z-50 focus:m-2 action">Skip to content</a>
      <aside className="workspace-side p-4">
        <Link href="/dashboard" aria-label="Adaptive Classroom dashboard" className="mb-8 flex items-center gap-3 rounded-lg">
          <span aria-hidden="true" className="action min-w-11 !p-0">A</span>
          <span className="nav-label leading-tight font-bold">Adaptive<br />Classroom</span>
        </Link>
        {navigation()}
        <button type="button" className="control mt-6 w-full !px-1" aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          aria-expanded={!collapsed} onClick={() => setCollapsed(!collapsed)}>
          <span aria-hidden="true">{collapsed ? "»" : "«"}</span><span className="nav-label ml-2">Collapse</span>
        </button>
      </aside>
      <div className="min-w-0">
        <header className="workspace-head flex min-h-18 items-center justify-between gap-3 px-4 sm:px-8">
          <button ref={drawerTrigger} type="button" className="control mobile-menu" aria-haspopup="dialog" onClick={() => drawer.current?.showModal()}>Menu</button>
          <span className="hidden text-sm font-semibold text-muted-foreground lg:block">Learning workspace</span>
          <details className="relative ml-auto">
            <summary className="control cursor-pointer">Account menu</summary>
            <div className="surface absolute right-0 z-20 mt-2 grid w-56 gap-3 p-4">
              <Link className="text-primary underline" href="/account">Account details</Link>
              <label className="grid gap-1 text-sm">Theme
                <select className="field" value={theme} onChange={(event) => selectTheme(event.target.value as Theme)}>
                  <option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option>
                </select>
              </label>
              <LogoutForm />
            </div>
          </details>
        </header>
        <main id="main-content" tabIndex={-1} className="mx-auto grid w-full max-w-6xl gap-7 p-4 sm:p-8">{children}</main>
      </div>
      <dialog ref={drawer} className="nav-drawer" aria-labelledby="workspace-menu" onClose={() => drawerTrigger.current?.focus()}>
        <h2 className="mb-4 text-xl font-bold" id="workspace-menu">Learning workspace</h2>
        {navigation(true)}
        <button type="button" className="control mt-5" onClick={() => drawer.current?.close()}>Close menu</button>
      </dialog>
    </div>
  );
}