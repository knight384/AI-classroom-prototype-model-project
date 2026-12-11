"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { ExamPlan } from "@/components/workspace/exam-plan";
import { classroomApi } from "@/lib/classroom-api";
import { StudyRequestError, studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Goal = components["schemas"]["ExamGoalView"];
type Body = components["schemas"]["ExamGoalBody"];
type Topic = components["schemas"]["TopicView"];

const path = "/api/classroom/study/exam-goals";
const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const empty: Body = { title: "", exam_date: "", timezone: "UTC", topics: [], daily_minutes: 30,
  study_days: [0, 1, 2, 3, 4], priority_topics: [] };

function toggle<T>(values: readonly T[], value: T) {
  return values.includes(value) ? values.filter((entry) => entry !== value) : [...values, value];
}

export function ExamGoals() {
  const [rows, setRows] = useState<Goal[]>();
  const [topics, setTopics] = useState<Topic[]>();
  const [body, setBody] = useState(empty);
  const [editing, setEditing] = useState<Goal>();
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [refresh, setRefresh] = useState(0);
  const [busy, setBusy] = useState(false);
  const pending = useRef<AbortController>(null);
  const receipt = useRef<{ payload: string; key: string }>(null);
  const title = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    void Promise.all([studyRequest<Goal[]>(path, { signal: controller.signal }), classroomApi.topics(controller.signal)])
      .then(([goals, curriculum]) => {
        if (controller.signal.aborted) return;
        setRows(goals);
        setTopics(curriculum);
      }, () => {
        if (!controller.signal.aborted) setError("Could not load examination goals and topics.");
      });
    return () => { controller.abort(); pending.current?.abort(); };
  }, [refresh]);

  function reset() {
    setEditing(undefined);
    setBody(empty);
  }

  async function save(target?: Goal, remove = false) {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setBusy(true);
    setNotice("");
    setError("");
    const endpoint = target ? path + "/" + target.id + (remove ? "/remove" : "/edit") : path;
    const goal = { ...body, timezone: editing ? body.timezone : Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC" };
    const payload = JSON.stringify(target ? { revision: target.revision, ...(remove ? {} : { goal }) } : goal);
    const signature = endpoint + payload;
    if (receipt.current?.payload !== signature) receipt.current = { payload: signature, key: crypto.randomUUID() };
    try {
      const updated = await studyRequest<Goal | undefined>(endpoint, {
        method: "POST", body: payload, signal: controller.signal,
        headers: { "Content-Type": "application/json", "Idempotency-Key": receipt.current.key },
      });
      if (controller.signal.aborted) return;
      receipt.current = null;
      setRows((current) => updated ? [updated, ...(current ?? []).filter((row) => row.id !== updated.id)]
        : current?.filter((row) => row.id !== target?.id));
      if (!remove || editing?.id === target?.id) reset();
      setNotice(remove ? "Goal deleted." : "Goal saved.");
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof StudyRequestError && failure.status === 409
        ? "This goal has changed or a limit was reached. Reload before retrying."
        : "Could not save the goal. Check the date and study preferences.");
    } finally {
      pending.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  return <>
    <header className="grid gap-2">
      <h1 className="text-4xl font-bold tracking-tight">Exam preparation</h1>
      <p className="text-muted-foreground">Set goals for the reviewed topics you want to study.</p>
      <Link className="underline" href="/exams/mock">Open timed mock examinations</Link>
    </header>
    {error && <section className="grid gap-2"><p role="alert">{error}</p>
      <button className="control justify-self-start" disabled={busy}
        onClick={() => { setError(""); setRefresh((value) => value + 1); }}>Reload goals</button>
    </section>}
    {notice && <p role="status">{notice}</p>}
    <section className="grid items-start gap-5 xl:grid-cols-2">
      <form className="surface grid min-w-0 gap-3 p-5" onSubmit={(event) => {
        event.preventDefault(); void save(editing);
      }}>
        <h2 className="text-xl font-semibold">{editing ? "Edit examination goal" : "New examination goal"}</h2>
        <label htmlFor="exam-title">Exam title</label>
        <input id="exam-title" ref={title} className="field w-full" maxLength={120} required
          value={body.title} onChange={(event) => setBody({ ...body, title: event.target.value })} />
        <label htmlFor="exam-date">Exam date</label>
        <input id="exam-date" className="field w-full" type="date" required
          value={body.exam_date} onChange={(event) => setBody({ ...body, exam_date: event.target.value })} />
        <label htmlFor="study-minutes">Daily study minutes</label>
        <input id="study-minutes" className="field w-28" type="number" min={15} max={360} required
          value={body.daily_minutes || ""} onChange={(event) => setBody({ ...body, daily_minutes: Number(event.target.value) })} />
        <fieldset className="grid gap-2"><legend className="font-semibold">Preferred study days</legend>
          <section className="flex flex-wrap gap-3">
            {days.map((day, index) => <label className="inline-flex gap-2" key={day}>
              <input type="checkbox" checked={body.study_days.includes(index)}
                onChange={() => setBody({ ...body, study_days: toggle(body.study_days, index) })} />
              {day}
            </label>)}
          </section>
        </fieldset>
        <fieldset className="grid gap-2"><legend className="font-semibold">Reviewed topics</legend>
          {topics?.map((topic) => <label key={topic.id} className="flex gap-2">
            <input type="checkbox" checked={body.topics.includes(topic.id)} onChange={() => {
              const selected = toggle(body.topics, topic.id);
              setBody({ ...body, topics: selected, priority_topics: body.priority_topics?.filter((id) => selected.includes(id)) });
            }} />
            {topic.label}
          </label>)}
        </fieldset>
        <fieldset className="grid gap-2" disabled={!body.topics.length}>
          <legend className="font-semibold">Priority topics</legend>
          {topics?.filter((topic) => body.topics.includes(topic.id)).map((topic) => <label key={topic.id} className="flex gap-2">
            <input type="checkbox" checked={body.priority_topics?.includes(topic.id) ?? false}
              onChange={() => setBody({ ...body, priority_topics: toggle(body.priority_topics ?? [], topic.id) })} />
            Prioritize {topic.label}
          </label>)}
        </fieldset>
        <section className="flex flex-wrap gap-2">
          <button className="action" disabled={busy || !topics || !body.topics.length || !body.study_days.length}>Save goal</button>
          {editing && <button type="button" className="control" disabled={busy} onClick={reset}>Cancel edit</button>}
        </section>
      </form>
      <section className="surface grid min-w-0 gap-3 p-5" aria-labelledby="saved-exam-goals">
        <h2 id="saved-exam-goals" className="text-xl font-semibold">Saved goals</h2>
        {!rows && !error && <p role="status">Loading goals.</p>}
        {rows?.length === 0 && <p>No examination goals yet.</p>}
        {rows?.map((row) => <article className="grid gap-2 rounded-lg border border-border p-3" key={row.id}>
          <h3 className="font-semibold [overflow-wrap:anywhere]">{row.goal.title}</h3>
          <p><time dateTime={row.goal.exam_date}>{row.goal.exam_date}</time> · {row.goal.daily_minutes} minutes per study day</p>
          <p>{row.goal.topics.map((id) => topics?.find((topic) => topic.id === id)?.label ?? id).join(", ")}</p>
          <section className="flex flex-wrap gap-2">
            <button className="control" type="button" disabled={busy} onClick={() => {
              setEditing(row); setBody(row.goal); title.current?.focus();
            }}>Edit goal</button>
            <button className="control" type="button" disabled={busy} onClick={() => {
              if (window.confirm("Delete this examination goal?")) void save(row, true);
            }}>Delete goal</button>
          </section>
          <ExamPlan key={row.revision} path={path + "/" + row.id + "/plan"} revision={row.revision} topics={topics ?? []} />
        </article>)}
      </section>
    </section>
  </>;
}
