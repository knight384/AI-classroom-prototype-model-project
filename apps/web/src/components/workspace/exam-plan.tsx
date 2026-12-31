"use client";

import { VoiceNarration } from "./voice-controls";

import { GuideLine } from "./guide-line";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Plan = components["schemas"]["StudyPlanPreview"];
type Activity = components["schemas"]["PlannedActivity"];
type Topic = components["schemas"]["TopicView"];

const labels = {
  lesson: "Study lesson",
  practice: "Practice assessment",
  remedial: "Targeted review and practice",
  flashcards: "Review due flashcards",
  final_review: "Final topic review",
};

function ActivityList({ rows, topics }: { rows: readonly Activity[]; topics: Topic[] }) {
  return <ul className="grid gap-1 pl-5 text-sm list-disc">
    {rows.map((row, index) => <li key={index}>
      {labels[row.kind]}
      {row.topic && " · " + (topics.find((topic) => topic.id === row.topic)?.label ?? row.topic)}
      {row.cards && " · " + row.cards + " cards"}
      {" · " + row.minutes + " min"}
    </li>)}
  </ul>;
}

export function ExamPlan({ path, topics, revision }: { path: string; topics: Topic[]; revision: number }) {
  const [plan, setPlan] = useState<Plan>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const pending = useRef<AbortController>(null);
  useEffect(() => () => pending.current?.abort(), []);
  async function load() {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setBusy(true);
    setError(false);
    try {
      const result = await studyRequest<Plan>(path, { signal: controller.signal });
      if (!controller.signal.aborted) setPlan(result);
    } catch {
      if (!controller.signal.aborted) { setPlan(undefined); setError(true); }
    } finally {
      pending.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  return <>
  <section className="grid min-w-0 gap-2 border-t border-border pt-2" aria-label="Study plan preview">
    <button type="button" className="control justify-self-start" disabled={busy} onClick={() => void load()}>
      {plan ? "Refresh study plan" : "Preview study plan"}
    </button>
    {busy && <p role="status">Calculating the current study plan.</p>}
    {error && <p role="alert">Could not calculate a study plan for this goal.</p>}
    {plan && <>
      <GuideLine state="reviewing">Check the proposed workload against your available time</GuideLine>
      <p className="study-kicker">Proposed schedule · Preview only</p>
      <p>{plan.scheduled_minutes} scheduled minutes across {plan.days.length} study days.</p>
      <p className="text-sm text-muted-foreground">Durations are estimates. Flashcard tasks use existing due dates over the next {plan.flashcard_window_days} days.</p>
      {!plan.days.length && <p>No activities could be scheduled before the exam.</p>}
      {plan.days.map((day) => <section className="revision-hint grid gap-1" key={day.day}>
        <h4 className="font-semibold"><time dateTime={day.day}>{day.day}</time></h4>
        <ActivityList rows={day.activities} topics={topics} />
      </section>)}
      {!!plan.unscheduled.length && <details>
        <summary className="cursor-pointer font-semibold">{plan.unscheduled.length} activities exceed available study time</summary>
        <p className="text-sm">Adjust the goal to add time or select fewer topics.</p>
        <ActivityList rows={plan.unscheduled} topics={topics} />
      </details>}
      <section className="flex flex-wrap gap-3">
        <Link href="/classroom" className="underline">Open classroom</Link>
        <Link href="/flashcards" className="underline">Open flashcards</Link>
      </section>
    </>}
  </section>
  <SavedChecklist path={path.replace(/\/plan$/, "/checklist")} revision={revision} topics={topics} />
  </>;
}
type Checklist = components["schemas"]["ChecklistView"];

function SavedChecklist({ path, revision, topics }: { path: string; revision: number; topics: Topic[] }) {
  const [value, setValue] = useState<Checklist | null>();
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState(false);
  const pending = useRef<AbortController>(null);
  useEffect(() => () => pending.current?.abort(), []);

  async function request(suffix = "", data?: object, success = "") {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setBusy(true);
    setError(false);
    setNotice("");
    try {
      const result = data ? await studyRequest<Checklist>(path + suffix, {
        method: "POST", body: JSON.stringify(data), signal: controller.signal,
        headers: { "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() },
      }) : (await studyRequest<components["schemas"]["ChecklistResult"]>(path, { signal: controller.signal })).checklist;
      if (!controller.signal.aborted) { setValue(result); setNotice(success); }
    } catch {
      if (!controller.signal.aborted) setError(true);
    } finally {
      pending.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  const checkpoint = value && { checklist_id: value.checklist_id, revision: value.revision };
  return <section aria-label="Saved study checklist" className="grid gap-2 border-t border-border pt-2">
    <button type="button" className="control justify-self-start" disabled={busy} onClick={() => void request()}>
      {value === undefined ? "Open study checklist" : "Reload study checklist"}
    </button>
    {error && <p role="alert">Could not update the checklist. Reload it and check the study day, workload and task order.</p>}
    {notice && <p role="status">{notice}</p>}
    {value === null && <button type="button" className="action justify-self-start" disabled={busy}
      onClick={() => void request("", { revision }, "Checklist saved.")}>Save a study checklist</button>}
    {value && checkpoint && <>
      <h4 className="study-kicker">Saved checklist · {value.today}</h4>
      {value.tasks.some(task => !task.completed_at && task.day && task.day < value.today) &&
        <GuideLine state="reviewing">Check missed tasks before rescheduling</GuideLine>}
      <p className="text-sm">Mark activities done yourself. Opening a lesson leaves your checklist unchanged.</p>
      <progress className="w-full accent-primary" aria-label="Checklist progress" max={value.tasks.length || 1} value={value.tasks.filter((task) => task.completed_at).length} />
      <p>{value.tasks.filter((task) => task.completed_at).length} of {value.tasks.length} activities completed.</p>
      {value.tasks.some((task) => !task.completed_at && task.day && task.day < value.today) &&
        <p className="revision-hint">Missed work stays on your list. Move a task yourself or request new slots for unfinished work.</p>}
      {!!value.tasks.some((task) => !task.completed_at && (!task.day || task.day < value.today)) &&
        <button type="button" className="control justify-self-start" disabled={busy}
          onClick={() => void request("/reschedule", checkpoint, "Available study slots updated.")}>
          Reschedule missed or unassigned activities
        </button>}
      <ol className="grid gap-2">
        {[...value.tasks].sort((a, b) => (a.day ?? "9999").localeCompare(b.day ?? "9999")).map((task) => {
          const heading = labels[task.activity.kind] + (task.activity.topic
            ? " · " + (topics.find((topic) => topic.id === task.activity.topic)?.label ?? task.activity.topic) : "");
          return <li key={task.id} className="grid gap-2 rounded-md border border-border p-2">
            <p className="font-semibold">{heading}</p>
            <VoiceNarration label="Read study activity" text={heading} />
            <p className="text-sm">
              {task.day ? <time dateTime={task.day}>{task.day}</time> : "Unassigned"}
              {" · " + task.activity.minutes + " min"}
              {task.completed_at ? " · Done" : task.day && task.day < value.today ? " · Missed" : task.day ? " · Scheduled" : ""}
            </p>
            <section className="flex flex-wrap gap-2">
              <button type="button" className="control" disabled={busy}
                aria-label={task.completed_at ? "Reopen " + heading : "Mark " + heading + " done"}
                onClick={() => void request("/" + task.id + "/complete", {
                  ...checkpoint, state: task.completed_at ? "todo" : "done",
                }, "Activity updated.")}>{task.completed_at ? "Reopen" : "Mark done"}</button>
              {!task.completed_at && <form className="flex flex-wrap gap-2" onSubmit={(event) => {
                event.preventDefault();
                const day = new FormData(event.currentTarget).get("day");
                void request("/" + task.id + "/move", { ...checkpoint, day }, "Activity moved.");
              }}>
                <input className="field max-w-full" type="date" name="day" required
                  min={task.earliest > value.today ? task.earliest : value.today} defaultValue={task.day ?? ""}
                  key={task.day ?? ""} aria-label={"New study date for " + heading} />
                <button className="control" disabled={busy}>Move</button>
              </form>}
            </section>
          </li>;
        })}
      </ol>
    </>}
  </section>;
}
