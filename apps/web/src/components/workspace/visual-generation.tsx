"use client";

import { useEffect, useRef, useState } from "react";

import { pollClassroom } from "@/lib/classroom-api";
import { studyApi, studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Schema = components["schemas"];
const jobs = "/api/classroom/study/visual-jobs";
const saved = "/api/classroom/study/saved-visuals";

export function VisualGeneration({ onResult }: { onResult: (row: Schema["SavedVisualView"]) => void }) {
  const [lessons, setLessons] = useState<Schema["LessonSummary"][]>([]);
  const [documents, setDocuments] = useState<Schema["StudyDocumentView"][]>([]);
  const [kind, setKind] = useState("lesson");
  const [source, setSource] = useState("");
  const [focus, setFocus] = useState("");
  const [pending, setPending] = useState<Schema["TutorJobView"]>();
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const action = useRef<AbortController | null>(null);
  const receipt = useRef<{ payload: string; key: string } | undefined>(undefined);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    void Promise.all([
      studyRequest<{ items: Schema["LessonSummary"][] }>("/api/classroom/lessons?limit=50", { signal }),
      studyApi.list(signal),
      studyRequest<Schema["TutorJobView"][]>(jobs, { signal }),
    ]).then(([history, files, active]) => {
      if (signal.aborted) return;
      setLessons(history.items.filter(({ status }) => status === "completed"));
      setDocuments(files.filter(({ status }) => status === "ready"));
      const requested = new URLSearchParams(location.search).get("document");
      if (requested && files.some((file) => file.id === requested && file.status === "ready")) {
        setKind("documents");
        setSource(requested);
      } else if (requested) setError("Source unavailable. Reopen your library and choose a ready document.");
      setPending(active[0]);
    }, () => { if (!signal.aborted) setError("Could not load visual sources."); });
    return () => { controller.abort(); action.current?.abort(); };
  }, []);

  async function run(task: (signal: AbortSignal) => Promise<void>) {
    if (action.current) return;
    const controller = new AbortController();
    action.current = controller;
    setError("");
    setStatus("Checking visual generation.");
    try {
      await task(controller.signal);
    } catch (problem) {
      if (!controller.signal.aborted) setError(problem instanceof Error ? problem.message : "Try again.");
    } finally {
      action.current = null;
      if (!controller.signal.aborted) setStatus("");
    }
  }

  async function follow(job: Schema["TutorJobView"], signal: AbortSignal) {
    setPending(job);
    const result = await pollClassroom(
      (deadline) => studyRequest<Schema["TutorJobView"]>(jobs + "/" + job.id, { signal: deadline }),
      ({ state }) => state === "queued" || state === "running",
      signal,
      ({ state }) => setStatus(state === "queued" ? "Visual queued." :
        state === "running" ? "Generating visual." : "Loading visual."),
    );
    setPending(undefined);
    receipt.current = undefined;
    if (result.state !== "succeeded") throw new Error("Visual generation could not finish.");
    const visual = await studyRequest<Schema["SavedVisualView"]>(saved + "/" + job.id, { signal });
    if (!signal.aborted) onResult(visual);
  }

  function generate() {
    const payload = JSON.stringify(kind === "lesson" ? { kind, lesson: source } :
      { kind, documents: [source], focus });
    if (receipt.current?.payload !== payload) receipt.current = { payload, key: crypto.randomUUID() };
    const key = receipt.current.key;
    void run(async (signal) => {
      const job = await studyRequest<Schema["TutorJobView"]>(jobs, {
        method: "POST", body: payload, signal,
        headers: { "Content-Type": "application/json", "Idempotency-Key": key },
      });
      await follow(job, signal);
    });
  }

  return <section className="surface grid gap-3 p-5 sm:p-7" aria-labelledby="generate-visual-title">
    <h2 id="generate-visual-title" className="text-xl font-semibold">Generate a private visual</h2>
    <form className="grid max-w-md gap-3" onSubmit={(event) => { event.preventDefault(); generate(); }}>
      <label htmlFor="visual-source-kind">Source type</label>
      <select id="visual-source-kind" className="field" value={kind} disabled={Boolean(status)}
        onChange={(event) => { setKind(event.target.value); setSource(""); }}>
        <option value="lesson">Completed lesson</option>
        <option value="documents">Private study document</option>
      </select>
      <label htmlFor="visual-source">Source</label>
      <select id="visual-source" className="field" value={source} required disabled={Boolean(status)}
        onChange={(event) => setSource(event.target.value)}>
        <option value="">Choose a source</option>
        {kind === "lesson" ? lessons.map((lesson) => <option key={lesson.lesson_id} value={lesson.lesson_id}>
          {lesson.topic_id} ({lesson.created_at.slice(0, 10)})
        </option>) : documents.map((file) => <option key={file.id} value={file.id}>{file.name}</option>)}
      </select>
      {kind === "documents" && <>
        <label htmlFor="visual-focus">Focus question</label>
        <input id="visual-focus" className="field" required maxLength={500} value={focus}
          disabled={Boolean(status)} onChange={(event) => setFocus(event.target.value)} />
      </>}
      <button className="action justify-self-start" disabled={Boolean(status) || Boolean(pending) || !source}>
        Generate visual
      </button>
    </form>
    {status && <p role="status">{status}</p>}
    {error && <p role="alert">{error}</p>}
    {pending && !status && <div className="flex flex-wrap gap-2">
      <button className="control" onClick={() => void run((signal) => follow(pending, signal))}>Check pending visual</button>
      <button className="control" onClick={() => void run(async (signal) => {
        await studyRequest<void>(saved + "/" + pending.id, { method: "DELETE", signal });
        setPending(undefined);
        receipt.current = undefined;
      })}>Cancel pending visual</button>
    </div>}
  </section>;
}
