"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { LoadingPanel } from "@/components/workspace/states";
import { pollClassroom } from "@/lib/classroom-api";
import { studyApi, studyRequest, StudyRequestError } from "@/lib/study-api";
import type { components, paths } from "@/types/api.generated";

type Schema = components["schemas"];
type Source = paths["/v1/study/notes"]["post"]["requestBody"]["content"]["application/json"];
type Library = {
  notes: Schema["NoteSummary"][];
  topics: Schema["TopicView"][];
  documents: Schema["StudyDocumentView"][];
  lessons: Schema["LessonSummary"][];
};
const base = "/api/classroom/study/notes";

function post<T>(path: string, value: object, signal: AbortSignal, key: string = crypto.randomUUID()) {
  return studyRequest<T>(path, {
    method: "POST", signal, body: JSON.stringify(value),
    headers: { "Content-Type": "application/json", "Idempotency-Key": key },
  });
}

export function NotesWorkspace() {
  const [library, setLibrary] = useState<Library>();
  const [note, setNote] = useState<Schema["NoteView"]>();
  const [kind, setKind] = useState<Source["kind"]>("topic");
  const [reference, setReference] = useState("");
  const [sources, setSources] = useState<string[]>([]);
  const [focus, setFocus] = useState("");
  const [title, setTitle] = useState("");
  const [learnerText, setLearnerText] = useState("");
  const [busy, setBusy] = useState("");
  const [pending, setPending] = useState<Schema["TutorJobView"]>();
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [conflict, setConflict] = useState(false);
  const dirty = Boolean(note && (title !== note.title || learnerText !== note.learner_text));
  useEffect(() => {
    if (!dirty) return;
    function warn(event: BeforeUnloadEvent) { event.preventDefault(); event.returnValue = true; }
    function leave(event: MouseEvent) {
      if (event.target instanceof Element && event.target.closest("a[href]") &&
          !event.defaultPrevented && !window.confirm("Leave and discard unsaved changes?")) {
        event.preventDefault();
      }
    }
    window.addEventListener("beforeunload", warn);
    document.addEventListener("click", leave, true);
    return () => {
      window.removeEventListener("beforeunload", warn);
      document.removeEventListener("click", leave, true);
    };
  }, [dirty]);
  const action = useRef<AbortController | null>(null);
  const generation = useRef<{ payload: string; key: string } | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    void Promise.all([
      studyRequest<Library["notes"]>(base, { signal }),
      studyRequest<Library["topics"]>("/api/classroom/topics", { signal }),
      studyApi.list(signal),
      studyRequest<Schema["TutorJobView"][]>(base + "/generation-jobs", { signal }),
      studyRequest<{ items: Library["lessons"] }>("/api/classroom/lessons?limit=50", { signal }),
    ]).then(([notes, topics, documents, jobs, history]) => {
      if (signal.aborted) return;
      const requested = new URLSearchParams(location.search).get("document");
      if (requested && documents.some((file) => file.id === requested && file.status === "ready")) {
        setKind("documents");
        setSources([requested]);
      } else if (requested) setError("Source unavailable. Reopen your library and choose a ready document.");
      setPending(jobs[0]);
      if (!signal.aborted) setLibrary({
        notes, topics, documents: documents.filter(({ status }) => status === "ready"), lessons: history.items.filter(({ status }) => status === "completed"),
      });
    }, (problem: unknown) => {
      if (!signal.aborted) setError(problem instanceof Error ? problem.message : "Could not load notes.");
    });
    return () => controller.abort();
  }, [attempt]);
  useEffect(() => () => action.current?.abort(), []);

  async function run(label: string, task: (signal: AbortSignal) => Promise<void>) {
    if (action.current) return;
    const controller = new AbortController();
    action.current = controller;
    setBusy(label);
    setStatus("");
    setError("");
    try {
      await task(controller.signal);
    } catch (problem) {
      if (!controller.signal.aborted) setError(problem instanceof Error ? problem.message : "Try again.");
    } finally {
      action.current = null;
      if (!controller.signal.aborted) setBusy("");
    }
  }

  function show(value: Schema["NoteView"]) {
    setConflict(false);
    setNote(value);
    setTitle(value.title);
    setLearnerText(value.learner_text);
    setLibrary((prior) => prior && ({
      ...prior, notes: [value, ...prior.notes.filter(({ id }) => id !== value.id)],
    }));
  }

  async function follow(job: Schema["TutorJobView"], signal: AbortSignal) {
    setPending(job);
    const result = await pollClassroom(
      (deadline) => studyRequest<Schema["TutorJobView"]>(base + "/generation-jobs/" + job.id, { signal: deadline }),
      ({ state }) => state === "queued" || state === "running",
      signal,
      ({ state }) => setBusy(state === "queued" ? "Study note queued." :
        state === "running" ? "Generating study note." : "Loading study note."),
    );
    if (signal.aborted) return;
    setPending(undefined);
    generation.current = null;
    if (result.state !== "succeeded") throw new Error("The note could not be generated. You can try again.");
    show(await studyRequest<Schema["NoteView"]>(base + "/" + job.id, { signal }));
    setStatus("Study note ready.");
  }

  function generate() {
    if (dirty) return;
    let source: Source;
    if (kind === "documents") {
      if (!sources.length || !focus.trim()) return;
      source = { kind, documents: sources, focus: focus.trim() };
    } else {
      if (!reference) return;
      source = kind === "topic" ? { kind, topic: reference } : { kind, lesson: reference };
    }
    const payload = JSON.stringify(source);
    if (generation.current?.payload !== payload) generation.current = { payload, key: crypto.randomUUID() };
    const key = generation.current.key;
    void run("Generating study note…", async (signal) => {
      const receipt = await post<Schema["TutorJobView"]>(base + "/generation-jobs", source, signal, key);
      await follow(receipt, signal);
    });
  }

  function download() {
    if (!note) return;
    void run("Preparing plain-text download…", async (signal) => {
      const { text } = await studyRequest<Schema["NoteExport"]>(base + "/" + note.id + "/export", { signal });
      if (signal.aborted) return;
      const url = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = "study-note.txt";
      link.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  }

  const disabled = Boolean(busy);
  const sections = note?.generated ? [
    ["Definitions", note.generated.definitions], ["Formulas", note.generated.formulas],
    ["Worked examples", note.generated.examples], ["Common mistakes", note.generated.mistakes],
    ["Revision questions", note.generated.revision_questions],
  ] as const : [];
  return <>
    <header><h1 className="text-4xl font-bold tracking-tight">Study notes</h1>
      <p className="mt-2 text-muted-foreground">Create a study guide and keep your own notes alongside it.</p>
    </header>
    {(busy || status || dirty) && <p role="status">{busy || (dirty ? "Unsaved changes" : status)}</p>}
    {error && <p role="alert">{error}</p>}
    {pending && !busy && <div className="flex flex-wrap gap-2">
      <button className="control" disabled={dirty} onClick={() => void run("Checking study note.", (signal) => follow(pending, signal))}>Check pending note</button>
      <button className="control" onClick={() => void run("Cancelling study note.", async (signal) => {
        await studyRequest<void>(base + "/generation-jobs/" + pending.id, { method: "DELETE", signal });
        if (!signal.aborted) {
          setPending(undefined);
          generation.current = null;
          setStatus("Study note cancelled.");
        }
      })}>Cancel pending note</button>
    </div>}
    {!library ? error ? <button className="control justify-self-start" onClick={() => { setError(""); setAttempt(attempt + 1); }}>Retry library</button>
      : <LoadingPanel label="Loading study notes…" /> : <>
      <div className="study-split">
      <div className="grid content-start gap-4">
      <form className="surface grid gap-3 p-5 sm:p-7" onSubmit={(event) => { event.preventDefault(); generate(); }}>
        <h2 className="text-xl font-bold">Generate a note</h2>
        <label htmlFor="note-kind">Source type</label>
        <select className="field max-w-md" id="note-kind" value={kind} disabled={disabled}
          onChange={(event) => { setKind(event.target.value as Source["kind"]); setReference(""); }}>
          <option value="topic">Reviewed topic</option><option value="lesson">Completed lesson</option>
          <option value="documents">Study documents</option>
        </select>
        {kind === "documents" ? <>
          <fieldset className="grid gap-1" disabled={disabled}>
            <legend>Select up to five documents</legend>
            {library.documents.length ? library.documents.map((item) => <label key={item.id} className="flex gap-2 break-all">
              <input type="checkbox" checked={sources.includes(item.id)} disabled={sources.length >= 5 && !sources.includes(item.id)}
                onChange={(event) => setSources(event.target.checked ? [...sources, item.id] : sources.filter((id) => id !== item.id))} />{item.name}
            </label>) : <Link className="underline" href="/study">Add study materials</Link>}
          </fieldset>
          <label htmlFor="note-focus">What should the note cover?</label>
          <input id="note-focus" className="field max-w-md" required maxLength={500} value={focus} disabled={disabled} onChange={(event) => setFocus(event.target.value)} />
        </> : <>
          <label htmlFor="note-source">{kind === "topic" ? "Reviewed topic" : "Completed lesson"}</label>
          <select className="field max-w-md" id="note-source" required value={reference} disabled={disabled} onChange={(event) => setReference(event.target.value)}>
            <option value="">Choose a source</option>
            {kind === "topic" ? library.topics.map((item) => <option key={item.id} value={item.id}>{item.label}</option>) :
              library.lessons.map((item) => <option key={item.lesson_id} value={item.lesson_id}>{item.topic_id} · {item.created_at.slice(0, 10)}</option>)}
          </select>
        </>}
        <button className="action justify-self-start" disabled={disabled || dirty || (kind === "documents" && sources.length === 0)}>Generate note</button>
      </form>
      <section className="surface grid gap-3 p-5 sm:p-7">
        <h2 className="text-xl font-bold">Your notes</h2>
        {library.notes.length ? <ul className="flex flex-wrap gap-2">
          {library.notes.map((item) => <li key={item.id}><button className="control break-all" disabled={disabled || dirty}
            onClick={() => void run("Opening note…", async (signal) => {
              const value = await studyRequest<Schema["NoteView"]>(base + "/" + item.id, { signal });
              if (!signal.aborted) show(value);
            })}>{item.title}</button></li>)}
        </ul> : <p>No notes yet.</p>}
      </section>
      </div>
      {!note && <aside className="surface grid content-start gap-3 p-6">
        <p className="study-kicker">Personal notebook</p>
        <h2 className="text-2xl font-bold">Build a study guide</h2>
        <p>Choose a source or open a saved note. Generated sections stay separate from your own writing.</p>
        <Link className="underline" href="/study">Browse materials</Link>
      </aside>}
      {note && <section className="surface grid min-w-0 gap-4 p-5 sm:p-7">
        <h2 className="break-words text-xl font-bold">{note.title}</h2>
        {note.generated ? <article className="study-evidence grid gap-3 [overflow-wrap:anywhere]">
          <h3 className="font-semibold">AI-generated study material</h3>
          <p>{note.generated.summary}</p>
          {sections.map(([label, lines]) => lines.length > 0 && <section key={label}>
            <h4 className="font-semibold">{label}</h4>
            <ul className="list-disc pl-5">{lines.map((line, index) => <li key={index}>{line}</li>)}</ul>
          </section>)}
          {note.sources.length > 0 && <ul aria-label="Source passages" className="grid gap-2">
            {note.sources.map((source) => <li key={source.id}>
              <Link className="text-primary underline" href={`/study?document=${encodeURIComponent(source.document_id)}&page=${source.page}`}>{source.document_name} · Page {source.page}</Link>
              <blockquote className="text-muted-foreground">{source.text}</blockquote>
            </li>)}
          </ul>}
        </article> : <p>Generated material was withdrawn because a source is unavailable. Your own notes are preserved.</p>}
        <form className="grid gap-3" onSubmit={(event) => {
          event.preventDefault();
          void run("Saving changes…", async (signal) => {
            const value = await post<Schema["NoteView"]>(base + "/" + note.id, { revision: note.revision, title, learner_text: learnerText }, signal)
              .catch((problem: unknown) => {
                if (problem instanceof StudyRequestError && problem.status === 409) setConflict(true);
                throw problem;
              });
            if (!signal.aborted) { show(value); setStatus("Changes saved."); }
          });
        }}>
          <h3 className="study-kicker">Your writing · Revision {note.revision}</h3>
          {dirty && <p>Save or discard your draft before switching notes. Downloads contain the saved revision.</p>}
          {conflict && <p role="alert">The saved revision changed. Copy your draft before reloading, then compare and reapply your changes.</p>}
          {(dirty || conflict) && <button className="control justify-self-start" type="button" disabled={disabled}
            onClick={() => {
              if (dirty && !window.confirm("Discard this draft and reload the saved revision?")) return;
              void run("Reloading saved revision…", async (signal) => {
                const latest = await studyRequest<Schema["NoteView"]>(base + "/" + note.id, { signal });
                if (!signal.aborted) show(latest);
              });
            }}>Reload saved revision</button>}
          <label htmlFor="note-title">Note title</label>
          <input id="note-title" className="field" required maxLength={120} value={title} onChange={(event) => setTitle(event.target.value)} disabled={disabled} />
          <label htmlFor="note-text">Your notes</label>
          <textarea id="note-text" className="field" rows={5} maxLength={6000} value={learnerText} onChange={(event) => setLearnerText(event.target.value)} disabled={disabled} />
          <button className="action justify-self-start" disabled={disabled || conflict}>Save changes</button>
        </form>
        <div className="flex flex-wrap gap-2">
          <button className="control" disabled={disabled} onClick={download}>Download plain text</button>
          <button className="control" disabled={disabled || dirty} onClick={() => dialog.current?.showModal()}>Delete note</button>
        </div>
        <Link className="underline" prefetch={false} href={`/flashcards?note=${encodeURIComponent(note.id)}`}>Choose a deck to review saved notes</Link>
      </section>}
      </div>
    </>}
    <dialog ref={dialog} aria-labelledby="delete-note-title" className="assessment-dialog surface m-auto w-[calc(100%-2rem)] max-w-md p-6 text-foreground">
      <h2 id="delete-note-title" className="font-bold">Delete this note?</h2>
      <div className="mt-4 flex flex-wrap gap-2">
        <button className="control" onClick={() => dialog.current?.close()}>Keep note</button>
        <button className="action" onClick={() => {
          if (!note) return;
          dialog.current?.close();
          void run("Deleting note…", async (signal) => {
            await studyRequest<void>(base + "/" + note.id, { method: "DELETE", signal });
            if (!signal.aborted) {
              setNote(undefined);
              setLibrary((prior) => prior && ({ ...prior, notes: prior.notes.filter(({ id }) => id !== note.id) }));
              setStatus("Note deleted.");
            }
          });
        }}>Delete note permanently</button>
      </div>
    </dialog>
  </>;
}