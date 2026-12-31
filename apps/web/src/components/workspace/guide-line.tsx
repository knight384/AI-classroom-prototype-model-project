"use client";

import type { catalog } from "@/lib/guides.generated";
import { useGuide } from "./guide-picker";

type State = (typeof catalog.states)[number];

// Current presentation only. Never use this label as historical turn attribution.
export function GuideLine({ state, children }: { state: State; children: string }) {
  const guide = useGuide();
  if (!guide) return null;
  return <p data-guide-state={state}
    className="my-1 flex min-w-0 flex-wrap items-baseline gap-x-2 gap-y-1 border-l-2 border-primary pl-3 text-sm [overflow-wrap:anywhere]">
    <span className="font-semibold text-primary">Current guide · <span>{guide.name} (AI)</span></span>
    <span className="text-muted-foreground">{children}</span>
  </p>;
}
