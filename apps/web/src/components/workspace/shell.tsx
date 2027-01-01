"use client";

import { SpeechProvider, SpeechSettings } from "./voice-controls";
import { PortraitMode, hasPortraits } from "./portrait";
import { GuidePicker, GuideContext } from "./guide-picker";
import { usePreferences } from "./preferences";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState, type ReactNode } from "react";

import { LogoutForm } from "@/components/auth-form";

export type Theme = "system" | "light" | "dark";

const sections = [
  { label: "Learn", links: [
    { href: "/dashboard", label: "Dashboard", icon: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z" },
    { href: "/classroom", label: "Classroom", icon: "M2 5q5-2 10 1 5-3 10-1v14q-5-2-10 1-5-3-10-1zM12 6v14" },
    { href: "/tutor", label: "Ask Anything", icon: "M4 4h16v13H9l-5 4zM8 9h8M8 13h5" },
    { href: "/visuals", label: "Visual learning", icon: "M3 3v18h18M6 16l5-6 4 2 6-8" },
  ] },
  { label: "Study", links: [
    { href: "/study", label: "Study materials", icon: "M2 6h8l2 3h10v11H2zM2 10h20" },
    { href: "/notes", label: "Study notes", icon: "M5 3h14v18H5zM9 8h6M9 12h6M9 16h3" },
    { href: "/flashcards", label: "Flashcards", icon: "M6 4h15v12H6zM3 8v12h14" },
  ] },
  { label: "Exam preparation", links: [
    { href: "/exams", label: "Goals and planner", icon: "M4 5h16v16H4zM8 3v5M16 3v5M4 10h16M8 15l3 3 5-5" },
    { href: "/exams/mock", label: "Timed mock exams", icon: "M12 6a8 8 0 1 0 .01 0M10 2h4M12 6V2M12 14l3-4" },
  ] },
  { label: "My progress", links: [
    { href: "/history", label: "History", icon: "M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v6l4 2" },
    { href: "/memory", label: "Memory", icon: "M12 3l10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5" },
    { href: "/account", label: "Account", icon: "M12 3a4 4 0 1 0 .01 0M4 21v-2a8 5 0 0 1 16 0v2z" },
  ] },
];

export function WorkspaceShell({ children, initialTheme, scope }: { children: ReactNode; initialTheme: Theme; scope?:string }) {
  const {guide,settings,update,controls,ended} = usePreferences(scope);
  const textOnly = settings.text_only;
  const path = usePathname();
  const account = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    // WebKit can blur the summary to body before an internal button click.
    // Dismiss only when an outside target actually receives input.
    function dismiss(event: Event) {
      const menu = account.current;
      if (menu?.open && event.target instanceof Node && !menu.contains(event.target)) {
        menu.open = false;
      }
    }
    document.addEventListener("pointerdown", dismiss, true);
    document.addEventListener("focusin", dismiss, true);
    return () => {
      document.removeEventListener("pointerdown", dismiss, true);
      document.removeEventListener("focusin", dismiss, true);
    };
  }, []);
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
            <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" strokeLinecap="round"><path d={icon} /></svg><span className="nav-label">{label}</span>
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
    <SpeechProvider sessionEnded={ended} path={path} preferences={settings} change={update}><PortraitMode.Provider value={{textOnly, toggle: () => update({text_only: !textOnly})}}>
    <div className="workspace" data-collapsed={collapsed}>
      <a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:z-50 focus:m-2 action">Skip to content</a>
      <aside className="workspace-side p-4">
        <Link href="/dashboard" aria-label="Adaptive Classroom dashboard" className="mb-4 flex items-center gap-3 rounded-lg">
          <span aria-hidden="true" className="grid size-11 shrink-0 place-items-center rounded-lg bg-primary text-primary-foreground">
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round">
              <path d="m5 24 11-19 11 19M5 24l11 3 11-3M11 17l5 2 5-2M16 19v8" />
            </svg>
          </span>
          <span className="nav-label leading-tight font-bold">Adaptive<br />Classroom</span>
        </Link>
        {navigation()}
        <button type="button" className="control mt-3 w-full !px-1" aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          aria-expanded={!collapsed} onClick={() => setCollapsed(!collapsed)}>
          <span aria-hidden="true">{collapsed ? "»" : "«"}</span><span className="nav-label ml-2">Collapse</span>
        </button>
      </aside>
      <div className="min-w-0">
        <header className="workspace-head flex min-h-18 items-center justify-between gap-3 px-4 sm:px-8">
          <button ref={drawerTrigger} type="button" className="control mobile-menu" aria-haspopup="dialog" onClick={() => drawer.current?.showModal()}>Menu</button>
          <span className="hidden text-sm font-semibold text-muted-foreground lg:block">{current?.label ?? "Learning workspace"}</span>
          {!ended && path !== "/account" && <GuidePicker current={guide} apply={item =>
            update({guide:item ? {collection:item.collection,character:item.id} : null})} />}
          <details key={path} ref={account} className="relative ml-auto" onKeyDown={(event) => {
            if (event.key === "Escape" && event.currentTarget.open) {
              event.currentTarget.open = false;
              event.currentTarget.querySelector("summary")?.focus();
            }
          }}>
            <summary className="control cursor-pointer">Account menu</summary>
            <div className="surface absolute right-0 z-20 mt-2 grid max-h-[65dvh] w-64 max-w-[calc(100vw-2rem)] gap-3 overflow-y-auto p-4">
              <p className="font-semibold">Appearance</p>
              {hasPortraits && <button type="button" className="control" aria-pressed={textOnly}
                onClick={() => update({text_only: !textOnly})}>Text only</button>}
              <label className="grid gap-1 text-sm">Theme
                <select className="field" value={theme} onChange={(event) => selectTheme(event.target.value as Theme)}>
                  <option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option>
                </select>
              </label>
              {!ended && <SpeechSettings />}
              {controls}
              {path !== "/account" && <LogoutForm />}
            </div>
          </details>
        </header>
        <main id="main-content" tabIndex={-1} className="mx-auto grid w-full max-w-6xl gap-7 p-4 sm:p-8"><GuideContext.Provider value={guide}>
          {ended && path !== "/account" ? <section role="alert" className="surface grid gap-3 p-5">
            <h1>Session changed</h1>
            {path === "/exams/mock" && <p>The exam clock continues. Resume with the same account to check saved answers and results.</p>}
            <a className="control" href={path === "/exams/mock" ? "/auth/login?next=/exams/mock" : "/auth/login"}>Sign in again</a>
          </section> : children}
        </GuideContext.Provider></main>
      </div>
      <dialog ref={drawer} className="nav-drawer" aria-labelledby="workspace-menu" onClose={() => drawerTrigger.current?.focus()}>
        <h2 className="mb-4 text-xl font-bold" id="workspace-menu">Learning workspace</h2>
        <button type="button" className="control mb-3" onClick={() => drawer.current?.close()}>Close menu</button>
        {navigation(true)}
      </dialog>
    </div>
    </PortraitMode.Provider></SpeechProvider>
  );
}