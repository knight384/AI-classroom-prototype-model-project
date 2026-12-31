"use client";

import { GuideLine } from "./guide-line";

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
  const [refresh, setRefresh] = useState(0);
  const [search, setSearch] = useState("");
  const [starting, setStarting] = useState<string | null>(null);
  const [startError, setStartError] = useState<{ topic: string; error: unknown } | null>(null);
  const mounted = useRef(false);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);
  const pending = useRef(false);
  const keys = useRef(new Map<string, string>());

  useEffect(() => {
    const controller = new AbortController();
    classroomApi.topics(controller.signal).then(
      (value) => { if (!controller.signal.aborted) setTopics({ value }); },
      (error: unknown) => { if (!controller.signal.aborted) setTopics({ error }); },
    );
    return () => controller.abort();
  }, [attempt]);

  useEffect(() => {
    if (!dashboard) return;
    const controller = new AbortController();
    classroomApi.history({ limit: 5 }, controller.signal).then(
      (value) => { if (!controller.signal.aborted) setHistory({ value }); },
      (error: unknown) => { if (!controller.signal.aborted) setHistory({ error }); },
    );
    return () => controller.abort();
  }, [dashboard, refresh]);

  function reload() {
    setTopics(null);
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
      if (mounted.current) router.push("/classroom/" + encodeURIComponent(lesson.lesson_id));
    } catch (error) {
      if (!mounted.current) return;
      pending.current = false;
      setStarting(null);
      setStartError({ topic: topic.id, error });
    }
  }

  const query = search.trim().toLocaleLowerCase();
  const filtered = topics?.value?.filter((item) => (item.label + " " + item.description).toLocaleLowerCase().includes(query));
  const recent = history?.value?.items.filter((lesson, i, items) =>
    items.findIndex(item => item.lesson_id === lesson.lesson_id) === i) ?? [];
  const resume = recent.find(item => item.status === "awaiting_answers");
  const remaining = recent.filter(item => item !== resume);
  const title = (id: string) => topics?.value?.find(topic => topic.id === id)?.label ?? id;
  return <>
    {dashboard ? <>
      <h1 className="dashboard-title font-bold">Learning dashboard</h1>
      <div className="dashboard-grid">
        <div className="lesson-overview grid content-start gap-5">
          {!history ? <LoadingPanel label="Loading recent lessons…" />
            : !history.value ? <section aria-label="Recent lessons">
              <h2 className="mb-3 text-xl font-bold">Recent lessons</h2>
              <ErrorPanel error={history.error} retry={() => { setHistory(null); setRefresh(n => n + 1); }} />
            </section>
            : <section className="surface lesson-focus">
              <p className="text-sm font-bold text-primary">{resume ? "Practice ready" : "New lesson"}</p>
              <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">{resume ? title(resume.topic_id) : "What will you study?"}</h2>
              <p className="mt-2 text-muted-foreground">{resume
                ? "Return to your practice from " + displayDate.format(new Date(resume.created_at)) + "."
                : recent.length ? "Choose another topic from the reviewed catalog." : "Choose a reviewed topic to start your first lesson."}</p>
              <Link className="action mt-5" href={resume ? "/classroom/" + encodeURIComponent(resume.lesson_id) : "/classroom"}>
                {resume ? "Continue learning" : "Browse topics"} <span aria-hidden="true" className="ml-3">→</span>
              </Link>
            </section>}
          {history?.value && <section aria-label="Recent activity">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-xl font-bold">{resume ? "Other recent lessons" : "Recent lessons"}</h2>
              <Link className="inline-flex min-h-11 items-center font-semibold text-primary underline" href="/history" prefetch={false}>All activity</Link>
            </div>
            <p className="mb-3 text-sm text-muted-foreground">{recent.length
              ? "Showing up to five lessons by start date."
              : "No lessons yet."}</p>
            {!!remaining.length && <ul className="divide-y divide-border">
              {remaining.map(lesson => <li key={lesson.lesson_id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div><p className="font-semibold">{title(lesson.topic_id)}</p>
                  <time dateTime={lesson.created_at} className="text-sm text-muted-foreground">{displayDate.format(new Date(lesson.created_at))}</time></div>
                <div className="flex flex-wrap items-center gap-3"><StatusChip status={lesson.status} />
                  <Link className="control" href={"/classroom/" + encodeURIComponent(lesson.lesson_id)}>
                    {lesson.status === "completed" ? "View lesson" : lesson.status === "failed" || lesson.status === "expired"
                      ? "Check recovery" : lesson.status === "awaiting_answers" ? "Resume practice" : "Check status"}
                  </Link></div>
              </li>)}
            </ul>}
          </section>}
        </div>
        <section aria-labelledby="tools" className="study-tools">
          <h2 id="tools" className="mb-3 text-xl font-bold">Study tools</h2>
          {[
            ["/study", "Open materials"], ["/notes", "Read your notes"],
            ["/flashcards", "Review cards"], ["/exams", "Plan exam preparation"], ["/exams/mock", "Take a timed mock"],
          ].map(([href, label]) => <Link key={href} href={href} prefetch={false}>{label}<span aria-hidden="true">→</span></Link>)}
        </section>
      </div>
    </> : <header>
      <p className="mb-2 text-sm font-semibold text-primary">AI Classroom</p>
      <h1 className="text-4xl font-bold tracking-tight">Choose a topic</h1>
      <GuideLine state="idle">Choose a reviewed lesson</GuideLine>
      <p className="mt-2 text-muted-foreground">Start with a reviewed topic from the classroom catalog.</p>
    </header>}
    <section aria-label="Reviewed topics" className="grid gap-4">
      {dashboard ? <h2 className="text-2xl font-bold tracking-tight">Reviewed topics</h2> : <label className="grid max-w-md gap-2 text-sm font-semibold">
        Search topics<input className="field w-full" type="search" value={search} onChange={(event) => setSearch(event.target.value)} />
      </label>}
      {!topics ? <LoadingPanel label="Loading reviewed topics…" />
        : !topics.value ? <ErrorPanel error={topics.error} retry={reload} />
        : !filtered?.length ? <p className="surface p-6 text-muted-foreground">{query ? "No topics match your search." : "No reviewed topics are currently available."}</p>
        : <ul className={dashboard ? "topic-preview grid gap-4" : "grid gap-4 sm:grid-cols-2 xl:grid-cols-3"}>
          {(dashboard ? filtered.slice(0, 3) : filtered).map((topic) => <li id={"topic-" + topic.id} tabIndex={-1} key={topic.id} className="surface scroll-mt-20 flex min-w-0 flex-col items-start gap-3 p-5">

            {dashboard ? <h3 className="text-lg font-bold">{topic.label}</h3> : <h2 className="text-lg font-bold">{topic.label}</h2>}
            <p className="mb-2 text-sm leading-relaxed text-muted-foreground">{topic.description}</p>
            <button type="button" className={dashboard ? "control mt-auto" : "action mt-auto"} disabled={starting !== null} onClick={() => void start(topic)} aria-label={(starting === topic.id ? "Starting " : "Start ") + topic.label}>
              {starting === topic.id ? "Starting…" : "Start lesson"} <span aria-hidden="true" className="ml-2">→</span>
            </button>
            {startError?.topic === topic.id && <ErrorPanel error={startError.error} retry={() => void start(topic)} />}
          </li>)}
        </ul>}
    </section>
  </>;
}
