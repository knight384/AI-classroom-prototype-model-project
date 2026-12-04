import Link from "next/link";

import { ClassroomApiError } from "@/lib/classroom-api";
import type { components } from "@/types/api.generated";

type Status = components["schemas"]["LessonSummary"]["status"];
export const lessonLabels: Record<Status, string> = {
  queued: "Queued", generating: "Generating", awaiting_answers: "Practice ready",
  scoring: "Scoring", completed: "Completed", failed: "Needs attention", expired: "Expired",
};

export function StatusChip({ status }: { status: Status }) {
  return <span className="status-chip" data-state={status}>{lessonLabels[status]}</span>;
}

export function LoadingPanel({ label }: { label: string }) {
  return <section className="surface grid gap-3 p-6" role="status">
    <p className="text-sm font-semibold">{label}</p>
    <div aria-hidden="true" className="skeleton h-5 w-2/3" /><div aria-hidden="true" className="skeleton h-4 w-full" />
    <div aria-hidden="true" className="skeleton h-4 w-4/5" />
  </section>;
}

export function ErrorPanel({ error, retry, signInHref = "/auth/login" }: { error: unknown; retry: () => void; signInHref?: string }) {
  const status = error instanceof ClassroomApiError ? error.status : 503;
  const message = status === 401 ? "Your session has expired. Sign in to continue."
    : status === 403 ? "Your account cannot access this workspace."
    : status === 404 ? "This classroom resource is unavailable."
    : status === 429 ? "The classroom is busy. Give it a moment before trying again."
    : "The classroom service is temporarily unavailable.";
  return <section className="surface grid justify-items-start gap-3 p-6">
    <p role="alert">{message}</p>
    {status === 401 ? <Link className="action" href={signInHref}>Sign in</Link>
      : status === 403 || status === 404 ? <Link className="control" href="/dashboard">Dashboard</Link>
      : <button className="control" type="button" onClick={retry}>Try again</button>}
  </section>;
}