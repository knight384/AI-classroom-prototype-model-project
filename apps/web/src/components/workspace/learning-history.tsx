"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { ErrorPanel, LoadingPanel, StatusChip } from "@/components/workspace/states";
import { classroomApi } from "@/lib/classroom-api";
import { useClassroomPages } from "@/lib/use-classroom-pages";

const historyDate = new Intl.DateTimeFormat("en", { dateStyle: "medium", timeZone: "UTC" });

export function LearningHistory() {
  const history = useClassroomPages(classroomApi.history);
  const [labels, setLabels] = useState(new Map<string, string>());
  const completed = history.items.filter(({ status }) => status === "completed").length;
  const topicCount = new Set(history.items.filter(({ status }) => status === "completed").map(({ topic_id }) => topic_id)).size;

  useEffect(() => {
    const controller = new AbortController();
    void classroomApi.topics(controller.signal).then((topics) => {
      if (!controller.signal.aborted) setLabels(new Map(topics.map(({ id, label }) => [id, label])));
    }).catch(() => undefined);
    return () => controller.abort();
  }, []);

  return <>
    <header>
      <h1 className="text-4xl font-bold tracking-tight">Learning history</h1>
      <p className="mt-2 text-muted-foreground">Reopen lessons and see how much classroom practice you have completed.</p>
    </header>
    {history.items.length > 0 && <section aria-labelledby="practice-summary" className="surface grid gap-3 p-5 sm:p-7">
      <h2 id="practice-summary" className="text-xl font-bold">Practice summary</h2>
      <p className="text-sm text-muted-foreground">{history.cursor ? "Counts cover the lessons loaded below." : "Counts cover the lessons shown below."}</p>
      <dl className="grid grid-cols-2 gap-4">
        <div><dt>Completed lessons</dt><dd className="text-3xl font-bold">{completed}</dd></div>
        <div><dt>Topics practiced</dt><dd className="text-3xl font-bold">{topicCount}</dd></div>
      </dl>
    </section>}
    <section className="grid gap-3" aria-labelledby="history-list">
      <h2 id="history-list" className="text-xl font-bold">Lessons</h2>
      {history.items.length > 0 && <ul className="surface divide-y divide-border">
        {history.items.map((lesson) => <li key={lesson.lesson_id} className="flex flex-wrap items-center justify-between gap-4 p-5">
          <div className="min-w-0">
            <p className="break-words font-semibold">{labels.get(lesson.topic_id) ?? lesson.topic_id.replaceAll("-", " ")}</p>
            <time dateTime={lesson.created_at} className="text-sm text-muted-foreground">{historyDate.format(new Date(lesson.created_at))}</time>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <StatusChip status={lesson.status} />
            <Link className="control" href={"/classroom/" + encodeURIComponent(lesson.lesson_id)}>{lesson.status === "completed" ? "View lesson" : "Open lesson"}</Link>
          </div>
        </li>)}
      </ul>}
      {history.loading && <LoadingPanel label="Loading learning history…" />}
      {history.problem && <ErrorPanel error={history.problem.error} retry={() => void history.load(history.problem?.more ? history.cursor : null)} />}
      {!history.loading && !history.problem && history.items.length === 0 && <div className="surface grid justify-items-start gap-3 p-5">
        <p>Your lesson history is empty.</p><Link className="action" href="/classroom">Browse topics</Link>
      </div>}
      {history.cursor && !history.problem && <button disabled={history.loading} className="control justify-self-start" type="button" onClick={() => void history.load(history.cursor)}>Load more lessons</button>}
    </section>
  </>;
}