"use client";

import { useEffect, useRef, useState } from "react";

import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Entry = components["schemas"]["ScheduledCard"];
type Review = components["schemas"]["ReviewView"];
const ratings = ["again", "hard", "good", "easy"] as const;

export function DeckReview({ path, onReview }: { path: string; onReview: () => void }) {
  const [rows, setRows] = useState<Entry[]>();
  const [open, setOpen] = useState(false);
  const [revealed, setRevealed] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const operation = useRef<AbortController>(null);
  const command = useRef<{ signature: string; key: string }>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const due = rows?.filter((row) => row.due_now);
  const current = due?.[0];

  useEffect(() => {
    const controller = new AbortController();
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
    void studyRequest<Entry[]>(path + "/review-queue?timezone=" + encodeURIComponent(zone), {
      signal: controller.signal,
    }).then(setRows, () => {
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

  return <section className="grid min-w-0 gap-3 border-t border-border pt-4" aria-labelledby="due-review">
    <h3 id="due-review" ref={heading} tabIndex={-1} className="text-lg font-semibold">Spaced review</h3>
    {error && <p role="alert">{error}</p>}
    {notice && <p role="status">{notice}</p>}
    {!rows && !error && <p role="status">Loading review queue.</p>}
    {due && <p>{due.length} cards due now</p>}
    {rows && !due?.length && <p>There are no cards due right now.</p>}
    <section className="flex flex-wrap gap-2">
      {Boolean(due?.length) && !open && <button type="button" className="action"
        onClick={() => { setOpen(true); heading.current?.focus(); }}>Start spaced review</button>}
      <button type="button" className="control" disabled={busy} onClick={() => {
        setError(""); setRevealed(false); setRefresh((value) => value + 1);
      }}>Reload review queue</button>
    </section>
    {open && current && <>
      <p className="whitespace-pre-wrap font-semibold [overflow-wrap:anywhere]">{current.card.content.prompt}</p>
      {revealed ? <>
        <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{current.card.content.answer}</p>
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
