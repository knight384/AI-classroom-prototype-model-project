const roles = {
  teacher: { label: "Teacher", icon: "✦", color: "text-primary bg-[var(--accent)]" },
  classmate: { label: "Classmate", icon: "◌", color: "text-[var(--ai)] bg-[var(--ai-surface)]" },
  quiz: { label: "Quiz Master", icon: "?", color: "text-[var(--warning)] bg-background" },
  tracker: { label: "Tracker", icon: "✓", color: "text-[var(--success)] bg-background" },
};

export function AgentLabel({ role }: { role: keyof typeof roles }) {
  const { label, icon, color } = roles[role];
  return <div className="flex items-center gap-3 font-semibold">
    <span aria-hidden="true" className={"grid h-10 w-10 place-items-center rounded-xl text-xl " + color}>{icon}</span>
    {label}
  </div>;
}

/** Render a deliberately limited block format as React text nodes. */
export function LessonText({ text }: { text: string }) {
  return <div className="grid min-w-0 gap-4 break-words leading-relaxed [overflow-wrap:anywhere]">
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