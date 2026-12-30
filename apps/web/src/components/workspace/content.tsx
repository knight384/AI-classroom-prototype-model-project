"use client";

import { useGuide } from "./guide-picker";

const roles = {
  teacher: {
    label: "Teacher", color: "text-primary bg-[var(--accent)]",
    details: "M7 10V8l2-3h6l2 3v2 M8 10h8 M7 21v-2l5-3 5 3v2 M10 19h4",
  },
  classmate: {
    label: "Classmate", color: "text-[var(--ai)] bg-[var(--ai-surface)]",
    details: "M7 10V8l3-3 2 2 2-2 3 3v2 M5 9v4h2m10-4h2v4h-2 M7 21v-2l5-3 5 3v2",
  },
  quiz: {
    label: "Quiz Master", color: "text-[var(--warning)] bg-background",
    details: "M7 10V7l5-2 5 2v3 M8 11h3m2 0h3 M7 21v-2l5-3 5 3v2 M12 17v4",
  },
  tracker: {
    label: "Tracker", color: "text-[var(--success)] bg-background",
    details: "M7 10V8l2-3 3 1 3-1 2 3v2 M7 12h3l1-2h2l1 2h3 M7 21v-2l5-3 5 3v2",
  },
};

export type AgentRole = keyof typeof roles;

export function AgentPortrait({ role, speaking = false }: { role: AgentRole; speaking?: boolean }) {
  const { color, details } = roles[role];
  return <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"
    data-speaking={speaking} className={"h-10 w-10 shrink-0 rounded-xl " + color + (speaking ? " motion-safe:animate-pulse" : "")}
    fill="none" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M7 10v2a5 5 0 0 0 10 0v-2" />
    <path d={details} />
    <path d={speaking ? "M11 13h2v2h-2z" : "M11 14q1 1 2 0"} />
  </svg>;
}

export function AgentLabel({ role, guide, activity }: { role: AgentRole; guide?: string; activity?: "speaking" | "listening" | "thinking" }) {
  const selected = useGuide();
  const name = guide ?? (role === "quiz" ? undefined : selected?.name);
  return <p className="flex flex-wrap items-center gap-3 font-semibold">
    <AgentPortrait role={role} speaking={activity === "speaking"} />
    {roles[role].label}{name && <span>{name} (AI)</span>}
    {activity && <span role="status" className="status-chip">{activity}</span>}
  </p>;
}

/** Render a deliberately limited block format as React text nodes. */
export function LessonText({ text }: { text: string }) {
  return <div className="lesson-copy grid min-w-0 gap-4 break-words [overflow-wrap:anywhere]">
    {text.trim().split(/\r?\n\s*\r?\n/).map((block, index) => {
      const lines = block.split(/\r?\n/);
      if (block.startsWith("```") && lines.length >= 3 && lines.at(-1)?.trim() === "```") {
        return <pre key={index} className="whitespace-pre-wrap rounded-lg bg-background p-3"><code>{lines.slice(1, -1).join("\n")}</code></pre>;
      }
      if (lines.length === 1 && /^#{1,6} /.test(block)) return <h3 key={index} className="font-bold">{block.replace(/^#{1,6} /, "")}</h3>;
      if (lines.every((line) => /^[-*] /.test(line))) {
        return <ul key={index} className="list-disc space-y-1 pl-6">{lines.map((line, i) => <li key={i}>{line.slice(2)}</li>)}</ul>;
      }
      return <p key={index} className="whitespace-pre-line">{block}</p>;
    })}
  </div>;
}