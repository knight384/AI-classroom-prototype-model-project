"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { classroomApi } from "@/lib/classroom-api";
import { ErrorPanel, LoadingPanel, StatusChip } from "@/components/workspace/states";
import type { components } from "@/types/api.generated";

type Topic = components["schemas"]["TopicView"];
type History = Awaited<ReturnType<typeof classroomApi.history>>;
type Result<T> = { value: T; error?: never } | { value?: never; error: unknown };

const displayDate = new Intl.DateTimeFormat("en", { dateStyle: "medium", timeZone: "UTC" });

export function StudyHome({ dashboard = false }: { dashboard?: boolean }) {
  const router = useRouter();
  const [topics, setTopics] = useState<Result<Topic[]> | null>(null);
  const [history, setHistory] = useState<Result<History> | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [search, setSearch] = useState("");
  const [starting, setStarting] = useState<string | null>(null);
  const [startError, setStartError] = useState<{ topic: string; error: unknown } | null>(null);
  const pending = useRef(false);
  const keys = useRef(new Map<string, string>());

  useEffect(() => {
    const controller = new AbortController();
    classroomApi.topics(controller.signal).then(
      (value) => { if (!controller.signal.aborted) setTopics({ value }); },
      (error: unknown) => { if (!controller.signal.aborted) setTopics({ error }); },
    );
    if (dashboard) classroomApi.history({ limit: 5 }, controller.signal).then(
      (value) => { if (!controller.signal.aborted) setHistory({ value }); },
      (error: unknown) => { if (!controller.signal.aborted) setHistory({ error }); },
    );
    return () => controller.abort();
  }, [dashboard, attempt]);

  function reload() {
    setTopics(null);
    setHistory(null);
    setAttempt((value) => value + 1);
  }

  async function start(topic: Topic) {
    if (pending.current || !topics?.value?.some((item) => item.id === topic.id)) return;
    pending.current = true;
    setStarting(topic.id);
    setStartError(null);
    const key = keys.current.get(topic.id) ?? crypto.randomUUID();
    keys.current.set(topic.id, key);
    try {
      const lesson = await classroomApi.create({ topic_id: topic.id }, key);
      router.push("/classroom/" + encodeURIComponent(lesson.lesson_id));
    } catch (error) {
      pending.current = false;
      setStarting(null);
      setStartError({ topic: topic.id, error });
    }
  }

  const query = search.trim().toLocaleLowerCase();
  const filtered = topics?.value?.filter((item) => (item.label + " " + item.description).toLocaleLowerCase().includes(query));
  return <>
    {dashboard ? <section className="study-hero">
      <svg aria-hidden="true" viewBox="0 0 260 200" fill="none" stroke="currentColor">
        <g opacity=".24">
          <circle cx="130" cy="100" r="92" />
          <path d="M8 100h244M130 2v196M40 10l180 180M40 190 220 10" strokeDasharray="3 5" />
        </g>
        {[-35, 35, 90].map(angle => <ellipse key={angle} cx="130" cy="100" rx="96" ry="37" transform={`rotate(${angle} 130 100)`} strokeWidth="1.6" />)}
        <g fill="currentColor"><circle cx="130" cy="100" r="9" /><circle cx="209" cy="45" r="5" /><circle cx="51" cy="45" r="5" /><circle cx="130" cy="196" r="3" /></g>
      </svg>
      <h1 className="max-w-xl text-4xl font-bold tracking-tight sm:text-5xl">Learning dashboard</h1>
      <p className="mt-3 max-w-md text-muted-foreground">Pick up a recent lesson or explore a reviewed topic at your own pace.</p>
      <Link className="action mt-6" href="/classroom">Browse topics <span aria-hidden="true" className="ml-2">→</span></Link>
    </section> : <header>
      <p className="mb-2 text-sm font-semibold text-primary">AI Classroom</p>
      <h1 className="text-4xl font-bold tracking-tight">Choose a topic</h1>
      <p className="mt-2 text-muted-foreground">Start with a reviewed topic from the classroom catalog.</p>
    </header>}
    {dashboard && <section className="grid gap-3" aria-labelledby="recent-title">
      <h2 id="recent-title" className="text-2xl font-bold tracking-tight">Recent lessons</h2>
      {!history ? <LoadingPanel label="Loading recent lessons…" />
        : !history.value ? <ErrorPanel error={history.error} retry={reload} />
        : history.value.items.length === 0 ? <p className="surface p-6 text-muted-foreground">Your lessons will appear here after you start learning.</p>
        : <ul className="surface divide-y divide-border">
          {history.value.items.map((lesson) => {
            const title = topics?.value?.find((topic) => topic.id === lesson.topic_id)?.label ?? lesson.topic_id;
            return <li key={lesson.lesson_id} className="flex flex-wrap items-center justify-between gap-3 p-4 sm:px-6">
              <div><p className="font-semibold">{title}</p><time dateTime={lesson.created_at} className="text-sm text-muted-foreground">{displayDate.format(new Date(lesson.created_at))}</time></div>
              <div className="flex flex-wrap items-center gap-3"><StatusChip status={lesson.status} />
                <Link className="control" href={"/classroom/" + lesson.lesson_id}>{lesson.status === "completed" ? "View lesson" : "Open lesson"}</Link></div>
            </li>;
          })}
        </ul>}
    </section>}
    <section aria-label="Reviewed topics" className="grid gap-4">
      {dashboard ? <h2 className="text-2xl font-bold tracking-tight">Reviewed topics</h2> : <label className="grid max-w-md gap-2 text-sm font-semibold">
        Search topics<input className="field w-full" type="search" value={search} onChange={(event) => setSearch(event.target.value)} />
      </label>}
      {!topics ? <LoadingPanel label="Loading reviewed topics…" />
        : !topics.value ? <ErrorPanel error={topics.error} retry={reload} />
        : !filtered?.length ? <p className="surface p-6 text-muted-foreground">{query ? "No topics match your search." : "No reviewed topics are currently available."}</p>
        : <ul className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {(dashboard ? filtered.slice(0, 3) : filtered).map((topic) => <li id={"topic-" + topic.id} tabIndex={-1} key={topic.id} className="surface scroll-mt-20 flex min-w-0 flex-col items-start gap-3 p-5">

            {dashboard ? <h3 className="text-lg font-bold">{topic.label}</h3> : <h2 className="text-lg font-bold">{topic.label}</h2>}
            <p className="mb-2 text-sm leading-relaxed text-muted-foreground">{topic.description}</p>
            <button type="button" className="action mt-auto" disabled={starting !== null} onClick={() => void start(topic)} aria-label={(starting === topic.id ? "Starting " : "Start ") + topic.label}>
              {starting === topic.id ? "Starting…" : "Start lesson"} <span aria-hidden="true" className="ml-2">→</span>
            </button>
            {startError?.topic === topic.id && <ErrorPanel error={startError.error} retry={() => void start(topic)} />}
          </li>)}
        </ul>}
    </section>
  </>;
}