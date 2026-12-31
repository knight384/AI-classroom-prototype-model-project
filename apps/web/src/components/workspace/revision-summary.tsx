"use client";

import { VoiceNarration } from "./voice-controls";

import { GuideLine } from "./guide-line";

import Link from "next/link";
import { useEffect, useState } from "react";

import { classroomApi } from "@/lib/classroom-api";
import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Snapshot = components["schemas"]["RevisionSnapshot"];
type Topic = components["schemas"]["TopicView"];
type Observation = components["schemas"]["MemoryItem"];

export function RevisionSummary({ revision, openDeck }: {
  revision: number;
  openDeck: (id: string) => void;
}) {
  const [snapshot, setSnapshot] = useState<Snapshot>();
  const [knowledge, setKnowledge] = useState<{ topics: Topic[]; memory: Observation[] }>();
  const [error, setError] = useState(false);
  const [memoryError, setMemoryError] = useState(false);
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
    void studyRequest<Snapshot>("/api/classroom/study/decks/revision?timezone=" + encodeURIComponent(zone),
      { signal: controller.signal }).then((result) => {
      if (!controller.signal.aborted) { setSnapshot(result); setError(false); }
    }, () => { if (!controller.signal.aborted) { setSnapshot(undefined); setError(true); } });
    return () => controller.abort();
  }, [revision, refresh]);

  useEffect(() => {
    const controller = new AbortController();
    void Promise.all([classroomApi.topics(controller.signal), classroomApi.memory({ limit: 50 }, controller.signal)])
      .then(([topics, memory]) => {
        if (!controller.signal.aborted) { setKnowledge({ topics, memory: memory.items }); setMemoryError(false); }
      }, () => { if (!controller.signal.aborted) { setKnowledge(undefined); setMemoryError(true); } });
    return () => controller.abort();
  }, [refresh]);

  const totals = snapshot?.decks.reduce((sum, deck) => ({
    due_now: sum.due_now + deck.due_now,
    due_today: sum.due_today + deck.due_today,
    overdue: sum.overdue + deck.overdue,
    new_cards: sum.new_cards + deck.new_cards,
  }), { due_now: 0, due_today: 0, overdue: 0, new_cards: 0 });

  const concepts = [...new Set(knowledge?.memory.filter((item) => item.status === "unresolved")
    .map((item) => item.concept_id))];
  const topics = knowledge?.topics.filter((topic) =>
    concepts.some((concept) => topic.focus_concepts.includes(concept))) ?? [];

  return <section className="surface grid min-w-0 gap-4 p-5" aria-labelledby="revision-centre">
    <header className="flex flex-wrap items-center justify-between gap-2">
      <h2 id="revision-centre" className="text-xl font-semibold">Revision centre</h2>
      <button type="button" className="control" onClick={() => setRefresh((value) => value + 1)}>Refresh revision</button>
    </header>
    <GuideLine state={error ? "error" : snapshot ? "reviewing" : "pending"}>
      {error ? "Revision unavailable" : snapshot ? "Compare due reviews with classroom evidence" : "Loading revision"}
    </GuideLine>
    {error && <p role="alert">Could not load your revision totals.</p>}
    {!snapshot && !error && <p className="revision-loading" role="status">Loading revision totals.</p>}
    {totals && <dl className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-5">
      <div><dt>Due now</dt><dd className="text-lg font-semibold">{totals.due_now}</dd></div>
      <div><dt>Scheduled today</dt><dd className="text-lg font-semibold">{totals.due_today}</dd></div>
      <div><dt>Overdue</dt><dd className="text-lg font-semibold">{totals.overdue}</dd></div>
      <div><dt>New cards</dt><dd className="text-lg font-semibold">{totals.new_cards}</dd></div>
      <div><dt>Reviews today</dt><dd className="text-lg font-semibold">{snapshot?.reviewed_today}</dd></div>
    </dl>}
    <nav className="flex flex-wrap gap-4 text-sm" aria-label="Revision resources">
      <Link className="underline" href="/memory">Review tentative observations</Link>
      <Link className="underline" href="/history">Check past lessons</Link>
      <Link className="underline" href="/exams">Plan study days</Link>
    </nav>
    {snapshot?.recall_estimate != null && <p className="text-sm text-muted-foreground">
      FSRS estimates {Math.round(snapshot.recall_estimate * 100)}% average recall across{" "}
      {snapshot.estimated_cards} reviewed cards at their current revisions. This is a scheduling estimate based on your ratings.
    </p>}
    {snapshot && <details>
      <summary className="cursor-pointer">Review history</summary>
      {snapshot.history.length ? <ol className="grid gap-1 pt-2">
        {snapshot.history.map(({ deck_title, current_revision, review }) => <li key={review.id}
          className="text-sm [overflow-wrap:anywhere]">
          {deck_title} · <span className="capitalize">{review.rating}</span> ·{" "}
          <time dateTime={review.reviewed_at}>{new Date(review.reviewed_at).toLocaleString()}</time>
          {!current_revision && " · Previous card version"}
        </li>)}
      </ol> : <p>No reviews recorded yet.</p>}
    </details>}
    {!!snapshot?.decks.some((deck) => deck.due_now > 0) && <ul className="flex flex-wrap gap-2">
      {snapshot.decks.filter((deck) => deck.due_now > 0).map((deck) => <li key={deck.id}>
        <button type="button" className="control max-w-full text-left [overflow-wrap:anywhere]"
          onClick={() => openDeck(deck.id)}>Open {deck.title} · {deck.due_now} due</button>
      </li>)}
    </ul>}
    {memoryError && <p role="status">Could not load classroom recommendations.</p>}
    {knowledge && <section className="grid gap-2" aria-label="Classroom recommendations">
      <h3 className="font-semibold">Concepts to revisit</h3>
      {concepts.length > 0 ? <>
        <p>Based on recent tentative classroom observations.</p>
            <VoiceNarration label="Read revision feedback" text={"Based on recent tentative classroom observations. Concepts to revisit. " + concepts.map(item => item.replaceAll("-", " ")).join(". ")} role="tracker" sourced />
        <ul className="list-inside list-disc">{concepts.map((concept) => <li key={concept}>{concept.replaceAll("-", " ")}</li>)}</ul>
        {topics.length > 0 && <p>Suggested lessons: {topics.map((topic) => topic.label).join(", ")}.{" "}
          <Link href="/classroom" className="underline">Open classroom</Link>
        </p>}
      </> : <p>No unresolved observations in your recent classroom memory.</p>}
    </section>}
  </section>;
}
