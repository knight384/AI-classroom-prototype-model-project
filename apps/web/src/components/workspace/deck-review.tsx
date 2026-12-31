"use client";

import { VoiceNarration } from "./voice-controls";

import { GuideLine } from "./guide-line";

import { useEffect, useRef, useState } from "react";

import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Entry = components["schemas"]["ScheduledCard"];
type Review = components["schemas"]["ReviewView"];
const ratings = ["again", "hard", "good", "easy"] as const;

export function DeckReview({ path, onReview }: { path: string; onReview: () => void }) {
  const [rows, setRows] = useState<Entry[]>();
  const [completed, setCompleted] = useState(0);
  const [open, setOpen] = useState(false);
  const [revealed, setRevealed] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const operation = useRef<AbortController>(null);
  const command = useRef<{ signature: string; key: string }>(null);
  const answer = useRef<HTMLHeadingElement>(null);
  useEffect(() => { if (revealed) answer.current?.focus(); }, [revealed]);
  const heading = useRef<HTMLHeadingElement>(null);
  const due = rows?.filter((row) => row.due_now);
  const current = due?.[0];

  useEffect(() => {
    const controller = new AbortController();
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
    void studyRequest<Entry[]>(path + "/review-queue?timezone=" + encodeURIComponent(zone), {
      signal: controller.signal,
    }).then((value) => { if (!controller.signal.aborted) setRows(value); }, () => {
      if (!controller.signal.aborted) setError("Could not load the review queue.");
    });
    return () => { controller.abort(); operation.current?.abort(); };
  }, [path, refresh]);

  async function rate(rating: Review["rating"]) {
    if (!current || !revealed || operation.current) return;
    const controller = new AbortController();
    operation.current = controller;
    setBusy(true);
    setError("");
    const body = JSON.stringify({
      revision: current.card.revision, previous_review: current.review?.id ?? null, rating,
    });
    const signature = current.card.id + body;
    if (command.current?.signature !== signature) {
      command.current = { signature, key: crypto.randomUUID() };
    }
    try {
      const review = await studyRequest<Review>(path + "/cards/" + current.card.id + "/review", {
        method: "POST", body, signal: controller.signal,
        headers: { "Content-Type": "application/json", "Idempotency-Key": command.current.key },
      });
      if (controller.signal.aborted) return;
      const next = new Date(review.due);
      setCompleted((value) => value + 1);
      setNotice("Review saved. Next due " + next.toLocaleString() + ".");
      setRows((previous) => previous?.map((row) => row.card.id === current.card.id
        ? { ...row, review, due_now: false } : row));
      setRevealed(false);
      command.current = null;
      onReview();
      heading.current?.focus();
    } catch {
      if (!controller.signal.aborted) setError("Could not confirm the review. Retry the same rating or reload the queue.");
    } finally {
      operation.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  return <section className="revision-session grid min-w-0 gap-3" aria-labelledby="due-review">
    <h3 id="due-review" ref={heading} tabIndex={-1} className="text-lg font-semibold">Spaced review</h3>
    {open && <GuideLine state={busy ? "pending" : revealed || !due?.length ? "reviewing" : "questioning"}>
      {busy ? "Saving rating" : !due?.length ? "Review summary" : revealed ? "Compare with your recall" : "Recall before revealing"}
    </GuideLine>}
    {error && <p role="alert">{error}</p>}
    <p className="text-sm text-muted-foreground">Rate your own recall to schedule the next review. Classroom scores stay separate.</p>
    <p role="status">{busy ? "Saving rating…" : notice}</p>
    {open && due && <div className="grid gap-2">
      <progress aria-label="Current review progress" className="w-full accent-primary" max={completed + due.length || 1} value={completed} />
      <p>{completed} reviewed this session · {due.length} remaining</p>
    </div>}
    {!rows && !error && <p role="status">Loading review queue.</p>}
    {due && <p>{due.length} cards due now</p>}
    {rows && !due?.length && <p>{completed > 0 ? "Review complete. " : ""}There are no cards due right now. Reload the queue later or add a card.</p>}
    <section className="flex flex-wrap gap-2">
      {Boolean(due?.length) && !open && <button type="button" className="action"
        onClick={() => { setOpen(true); heading.current?.focus(); }}>Start spaced review</button>}
      <button type="button" className="control" disabled={busy} onClick={() => {
        setError(""); setNotice(""); setRows(undefined); setOpen(false); setCompleted(0); setRevealed(false); setRefresh((value) => value + 1);
      }}>Reload review queue</button>
    </section>
    {open && current && <>
      <p className="study-kicker">Question · {completed + 1}</p>
      <p className="whitespace-pre-wrap text-xl font-semibold [overflow-wrap:anywhere]">{current.card.content.prompt}</p>
            <VoiceNarration label="Read review question" text={current.card.content.prompt} sourced />
      {revealed ? <>
        <h4 tabIndex={-1} ref={answer} className="study-kicker">Answer revealed</h4>
        <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{current.card.content.answer}</p>
            <VoiceNarration label="Read revealed answer" text={current.card.content.answer} sourced />
        <p className="text-sm text-muted-foreground">Rate how well you recalled the answer.</p>
        <section className="flex flex-wrap gap-2" aria-label="Recall rating">
          {ratings.map((rating) => <button type="button" className="control capitalize" key={rating}
            disabled={busy} onClick={() => void rate(rating)}>{rating}</button>)}
        </section>
      </> : <button type="button" className="control justify-self-start"
        onClick={() => setRevealed(true)}>Show review answer</button>}
    </>}
  </section>;
}
