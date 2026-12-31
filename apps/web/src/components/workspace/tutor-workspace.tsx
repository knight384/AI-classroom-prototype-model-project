"use client";

import { CurrentPortrait } from "./guide-picker";

import { catalog } from "@/lib/guides.generated";
import { useGuide } from "./guide-picker";
import { stopVoice } from "@/lib/voice";
import { onWithdrawal, withdrawn } from "@/lib/withdrawal";
import type { TutorQuestion } from "@/lib/tutor-api";
import Link from "next/link";
import { VoiceDictation, VoiceNarration } from "@/components/workspace/voice-controls";
import { useEffect, useRef, useState } from "react";

import { LoadingPanel } from "@/components/workspace/states";
import { pollClassroom } from "@/lib/classroom-api";
import { studyApi, StudyRequestError, type StudyDocument } from "@/lib/study-api";
import { tutorApi, type Conversation, type Transcript, type TutorJob } from "@/lib/tutor-api";

type Mode = NonNullable<TutorQuestion["mode"]>;
const modes: Record<Mode, string> = {
  direct: "Direct explanation", socratic: "Socratic question", hint: "Next hint",
  predict: "Make a prediction", simpler: "Simpler explanation", deeper: "Go deeper",
  example: "Worked example", check: "Knowledge check", clarify: "Check my understanding",
};

function PagePreview({ id, page, name }: { id: string; page: number; name: string }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [visible, show] = useState(false);
  const [text, setText] = useState("");
  useEffect(() => {
    if (!visible) return;
    const request = new AbortController();
    const modal = dialog.current;
    const close = () => modal?.close();
    window.addEventListener("pagehide", close);
    window.addEventListener("blur", close);
    void studyApi.page(id, page, request.signal).then(
      (value) => { if (!request.signal.aborted) setText(value.text || "No extracted text."); },
      (error: unknown) => {
        if (request.signal.aborted) return;
        if (error instanceof StudyRequestError && error.status === 401) withdrawn("session-ended");
        else if (error instanceof StudyRequestError && [403,404,410].includes(error.status)) withdrawn(id);
        else setText("Source unavailable. Close the preview and reopen your conversation.");
      },
    );
    return () => {
      request.abort();
      window.removeEventListener("pagehide", close);
      window.removeEventListener("blur", close);
    };
  }, [id, page, visible]);
  return <>
    <button className="control justify-self-start" aria-haspopup="dialog"
      onClick={() => { show(true); dialog.current?.showModal(); }}>Preview page {page}</button>
    <dialog ref={dialog} aria-label="Source preview" onClose={() => { show(false); setText(""); }}
      className="assessment-dialog surface m-auto max-h-[80dvh] w-[calc(100%-2rem)] max-w-2xl overflow-auto p-5 text-foreground">
      <button className="control" onClick={() => dialog.current?.close()}>Return to conversation</button>
      <h3 className="my-4 font-bold">{name} · Page {page}</h3>
      <p className="whitespace-pre-wrap leading-relaxed [overflow-wrap:anywhere]" role="status">{text || "Loading page…"}</p>
    </dialog>
  </>;
}

function attribution(ref: Transcript["turns"][number]["guide"]) {
  if (!ref) return "AI tutor";
  const guide = catalog.entries.find(item => item.collection === ref.collection && item.id === ref.id);
  return guide ? guide.name + " · " + guide.style : "AI tutor · Previous guide unavailable";
}

export function TutorWorkspace() {
  const guide = useGuide();
  const [mode, setMode] = useState<Mode>("direct");
  const [waiting, setWaiting] = useState("");
  const [notice, setNotice] = useState("");
  const [library, setLibrary] = useState<{ conversations: Conversation[]; documents: StudyDocument[] }>();
  const [transcript, setTranscript] = useState<Transcript>();
  const [title, setTitle] = useState("");
  const [question, setQuestion] = useState("");
  const [sources, setSources] = useState<string[]>([]);
  const [activity, setActivity] = useState("");
  const [error, setError] = useState<unknown>();
  const [refresh, reload] = useState(0);
  const operation = useRef<AbortController | null>(null);
  const retry = useRef<{ body: string; key: string } | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const deleteButton = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    const unsubscribe = onWithdrawal(id => { if (id === "session-ended") controller.abort(); });
    void Promise.all([tutorApi.list(controller.signal), studyApi.list(controller.signal)]).then(
      ([conversations, documents]) => {
        if (controller.signal.aborted) return;
        const requested = new URLSearchParams(location.search).get("document");
        if (requested && documents.some((file) => file.id === requested && file.status === "ready")) setSources([requested]);
        setLibrary({ conversations, documents: documents.filter(({ status }) => status === "ready") });
      },
      (problem: unknown) => { if (!controller.signal.aborted) setError(problem); },
    );
    return () => { controller.abort(); unsubscribe(); };
  }, [refresh]);

  useEffect(() => () => operation.current?.abort(), []);

  useEffect(() => {
    const ids = new Set(sources);
    for (const turn of transcript?.turns ?? []) {
      for (const source of turn.citations ?? []) ids.add(source.document_id);
    }
    const controller = new AbortController();
    function invalidate(id: string) {
      if (id === "session-ended") {
        stopVoice();
        operation.current?.abort();
        operation.current = null;
        retry.current = null;
        setActivity("");
        setWaiting("");
        setLibrary(undefined);
        setTranscript(undefined);
        setSources([]);
        setTitle("");
        setQuestion("");
        setError(new StudyRequestError(401, "Session changed. Sign in again."));
        return;
      }
      setLibrary(current => current && ({ ...current, documents: current.documents.filter(doc => doc.id !== id) }));
      if (!ids.has(id)) return;
      stopVoice();
      operation.current?.abort();
      operation.current = null;
      retry.current = null;
      setActivity("");
      setWaiting("");
      setSources(current => current.filter(value => value !== id));
      setTranscript(current => current && ({ ...current, turns: current.turns.map(turn =>
        turn.citations?.some(source => source.document_id === id)
          ? { question: turn.question, answer: null, withdrawn: true, citations: [] } : turn) }));
      setNotice("Source unavailable. Dependent answers and playback were removed. Review your sources before asking again.");
    }
    const unsubscribe = onWithdrawal(invalidate);
    async function recheck() {
      if (!ids.size || document.hidden) return;
      try {
        const files = await studyApi.list(controller.signal);
        if (controller.signal.aborted) return;
        const ready = new Set(files.filter(row => row.status === "ready").map(row => row.id));
        for (const id of ids) if (!ready.has(id)) invalidate(id);
      } catch {
        if (!controller.signal.aborted) for (const id of ids) invalidate(id);
      }
    }
    document.addEventListener("visibilitychange", recheck);
    return () => {
      controller.abort();
      unsubscribe();
      document.removeEventListener("visibilitychange", recheck);
    };
  }, [sources, transcript]);

  async function run(label: string, execute: (signal: AbortSignal) => Promise<void>) {
    if (operation.current) return;
    const controller = new AbortController();
    operation.current = controller;
    setNotice("");
    setError(undefined);
    setActivity(label);
    try {
      await execute(controller.signal);
    } catch (problem) {
      if (!controller.signal.aborted) {
        if (problem instanceof StudyRequestError && problem.status === 401) withdrawn("session-ended");
        else setError(problem);
      }
    } finally {
      if (operation.current === controller) {
        operation.current = null;
        setWaiting("");
        if (!controller.signal.aborted) setActivity("");
      }
    }
  }

  function save(label: string) {
    if (!title.trim()) return;
    void run(label, async (signal) => {
      const item = transcript ? await tutorApi.rename(transcript.id, title.trim(), signal) :
        await tutorApi.create(title.trim(), signal);
      if (signal.aborted) return;
      setLibrary((current) => current && ({
        ...current, conversations: [item, ...current.conversations.filter(({ id }) => id !== item.id)],
      }));
      setTranscript((current) => ({ ...item, turns: current?.turns ?? [] }));
      setTitle(item.title);
    });
  }

  async function waitForAnswer(id: string, job: TutorJob, signal: AbortSignal) {
    const result = await pollClassroom(
      (deadline) => tutorApi.status(id, job.id, deadline),
      ({ state }) => state === "queued" || state === "running",
      signal,
      ({ state }) => !signal.aborted && setActivity(state === "queued" ? "Tutor question queued." :
        state === "running" ? "Tutor is generating an answer." : "Loading tutor response."),
    );
    if (result.state !== "succeeded") {
      retry.current = null;
      throw new StudyRequestError(503, "The tutor could not complete this answer. You can ask again.");
    }
    const answer = await tutorApi.read(id, signal);
    const latest = answer.turns.at(-1);
    if (!signal.aborted && latest && !latest.withdrawn) {
      setNotice("New reply from " + attribution(latest.guide) + ". Review the latest answer below.");
    }
    return answer;
  }

  function open(id: string) {
    void run("Loading conversation…", async (signal) => {
      const item = await tutorApi.read(id, signal);
      if (signal.aborted) return;
      setTranscript(item);
      setTitle(item.title);
      setQuestion("");
      setSources([]);
      retry.current = null;
      const [pending] = await tutorApi.pending(id, signal);
      const updated = pending ? await waitForAnswer(id, pending, signal) : await tutorApi.read(id, signal);
      if (!signal.aborted) setTranscript(updated);
    });
  }

  function ask() {
    if (!transcript || !question.trim()) return;
    const payload = { question: question.trim(), documents: sources, mode,
      ...(guide && { guide: { collection: guide.collection, id: guide.id } }) };
    const body = JSON.stringify([transcript.id, payload]);
    if (retry.current?.body !== body) retry.current = { body, key: crypto.randomUUID() };
    const key = retry.current.key;
    void run("Waiting for a tutor answer…", async (signal) => {
      setWaiting(attribution(guide));
      const accepted = await tutorApi.ask(transcript.id, payload, key, signal);
      if (signal.aborted) return;
      if (accepted.state === "queued") setActivity("Tutor question queued.");
      const answer = await waitForAnswer(transcript.id, accepted, signal);
      if (signal.aborted) return;
      setTranscript(answer);
      setQuestion("");
      retry.current = null;
    });
  }

  function remove() {
    if (!transcript) return;
    dialog.current?.close();
    void run("Deleting conversation…", async (signal) => {
      await tutorApi.remove(transcript.id, signal);
      if (signal.aborted) return;
      setLibrary((current) => current && ({
        ...current, conversations: current.conversations.filter(({ id }) => id !== transcript.id),
      }));
      startNew();
    });
  }

  function startNew() {
    setTranscript(undefined);
    setTitle("");
    setQuestion("");
    setSources([]);
    retry.current = null;
  }

  return <>
    <header>
      <h1 className="text-4xl font-bold tracking-tight">Ask Anything</h1><CurrentPortrait expression={activity ? "waiting" : "neutral"} />
      <p className="mt-2 text-muted-foreground">Ask a study question and optionally select sources from your private library.</p>
    </header>
    <section className="surface grid gap-2 p-4" aria-label="Tutor settings">
      <p className="study-kicker">Next question · AI tutor</p>
      <p className="font-semibold" aria-live="polite">{attribution(guide)}</p>
      <p className="text-sm text-muted-foreground">{guide?.description ?? "Choose a guide for a teaching style or continue with the standard tutor."}</p>
    </section>
    <div role="status" aria-atomic="true" className="empty:sr-only">{activity
      ? (waiting ? waiting + " · " : "") + activity : notice}</div>
    {waiting && <button type="button" className="control justify-self-start" onClick={() => {
      operation.current?.abort();
      operation.current = null;
      setActivity("");
      setWaiting("");
      setNotice("Stopped waiting. An accepted question may still finish. Reopen the conversation to check before asking again.");
    }}>Stop waiting</button>}
    {error ? <p role="alert">{error instanceof StudyRequestError ? error.message : "The request did not finish. Try again."}
      {error instanceof StudyRequestError && error.status === 401 && <> <Link className="underline" href="/auth/login">Sign in</Link></>}
    </p> : null}
    {!library ? error ? <button className="control justify-self-start" onClick={() => { setError(undefined); reload(refresh + 1); }}>Retry library</button>
      : <LoadingPanel label="Loading conversations and study materials…" /> : <>
      <div className="study-split">
      <section className="surface grid min-w-0 content-start gap-4 p-5" aria-labelledby="conversation-list">
        {!transcript && <>
          <label className="text-xl font-bold" htmlFor="question-draft">What are you studying?</label>
          <textarea className="field w-full" id="question-draft" rows={3} maxLength={500} value={question}
            onChange={(event) => setQuestion(event.target.value)} disabled={Boolean(activity)} />
          <p className="text-sm text-muted-foreground">Draft a question, then name your new conversation. Opening an existing one clears this draft.</p>
        </>}
        <h2 id="conversation-list" className="text-xl font-bold">Your conversations</h2>
        {library.conversations.length ? <ul className="flex flex-wrap gap-2">
          {library.conversations.map((item) => <li key={item.id}>
            <button className="control max-w-full break-all" disabled={Boolean(activity)} aria-pressed={item.id === transcript?.id} onClick={() => open(item.id)}>{item.title}</button>
          </li>)}
        </ul> : <p>No conversations yet.</p>}
        {transcript && <button className="control justify-self-start" disabled={Boolean(activity)} onClick={startNew}>New conversation</button>}
        <form className="grid justify-items-start gap-2" onSubmit={(event) => {
          event.preventDefault(); save(transcript ? "Renaming conversation…" : "Creating conversation…");
        }}>
          <label htmlFor="tutor-title">Conversation title</label>
          <input id="tutor-title" className="field w-full max-w-md" required maxLength={120} value={title} disabled={Boolean(activity)} onChange={(event) => setTitle(event.target.value)} />
          <button className="action" disabled={Boolean(activity)}>{transcript ? "Rename conversation" : "Create conversation"}</button>
        </form>
      </section>
      {!transcript && <aside className="surface grid content-start gap-3 p-6">
        <p className="study-kicker">Private tutor</p>
        <h2 className="text-2xl font-bold">Check answers against your sources</h2>
        {library.documents.filter((item) => sources.includes(item.id)).map((item) => <p key={item.id}>Selected document · {item.name}</p>)}
        <p>Choose up to five ready documents. Preview cited pages here without losing your place.</p>
        <Link href="/study" className="underline">Browse materials</Link>
      </aside>}
      {transcript && <section className="surface grid min-w-0 gap-4 p-5 sm:p-7" aria-labelledby="tutor-transcript">
        <h2 id="tutor-transcript" className="break-words text-xl font-bold">{transcript.title}</h2>
        <button ref={deleteButton} type="button" className="control justify-self-start" disabled={Boolean(activity)} onClick={() => dialog.current?.showModal()}>Delete conversation</button>
        {!transcript.turns.length ? <p>No questions yet.</p> : <ol className="grid gap-4">
          {transcript.turns.map((turn, index) => <li key={index} className="study-evidence grid gap-2">
            <p className="font-semibold whitespace-pre-wrap [overflow-wrap:anywhere]">{turn.question}</p>
            {!turn.withdrawn && <p className="study-kicker">{attribution(turn.guide)} · {turn.citations?.length ? "Document sources" : "No supporting citations"}</p>}
            {turn.mode && !turn.withdrawn && <p className="text-sm">{modes[turn.mode]}</p>}
            <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{turn.withdrawn ? "This answer was withdrawn because a source was deleted." : turn.answer}</p>
            {!turn.withdrawn && turn.answer && <VoiceNarration sourced={Boolean(turn.citations?.length)} key={turn.answer} text={turn.answer} label="Read tutor answer" />}
            {!turn.withdrawn && Boolean(turn.citations?.length) && <ul className="grid gap-2" aria-label="Sources">
              {turn.citations?.map((source) => <li key={source.id} className="grid gap-1">
                <Link className="text-primary underline [overflow-wrap:anywhere]" href={`/study?document=${encodeURIComponent(source.document_id)}&page=${source.page}`}>{source.document_name} · Page {source.page}</Link>
                <PagePreview id={source.document_id} page={source.page} name={source.document_name} />
                <blockquote className="text-sm text-muted-foreground [overflow-wrap:anywhere]">{source.text}</blockquote>
                <div className="flex flex-wrap gap-3 text-sm">
                  {([["visuals","Explore diagrams"],["notes","Prepare notes"],["flashcards","Review card drafts"]] as const).map(([route,label]) =>
                    <Link key={route} prefetch={false} className="underline" href={`/${route}?document=${encodeURIComponent(source.document_id)}`}>{label}</Link>)}
                  <Link className="underline" prefetch={false} href={`/exams?document=${encodeURIComponent(source.document_id)}&page=${source.page}`}>Plan revision</Link>
                </div>
                <p className="text-sm text-muted-foreground">Tools use the whole document. Confirm the source before generating. If unavailable, reopen your library. Planning uses reviewed topics only.</p>
              </li>)}
            </ul>}
          </li>)}
        </ol>}
        <form className="grid gap-3" onSubmit={(event) => { event.preventDefault(); ask(); }}>
          <label htmlFor="teaching-mode">Teaching approach</label>
          <select className="field w-full" id="teaching-mode" value={mode}
            onChange={event => setMode(event.target.value as Mode)}>
            {Object.entries(modes).map(([id,label]) => <option key={id} value={id}>{label}</option>)}
          </select>
          <p className="text-sm text-muted-foreground" role="status">Next question · {modes[mode]}. Change any time. Include your attempt for another hint.</p>
          <label htmlFor="tutor-question">Your question</label>
          <textarea id="tutor-question" className="field w-full" required maxLength={500} rows={3} value={question} disabled={Boolean(activity)} onChange={(event) => setQuestion(event.target.value)} />
          <VoiceDictation key={transcript.id} disabled={Boolean(activity)} onConfirm={setQuestion} />
          <fieldset className="grid gap-2" disabled={Boolean(activity)}>
            <legend className="font-semibold">Study sources (optional, up to five)</legend>
            {library.documents.length ? library.documents.map((document) => <label key={document.id} className="flex items-center gap-2 [overflow-wrap:anywhere]">
              <input type="checkbox" checked={sources.includes(document.id)} disabled={sources.length >= 5 && !sources.includes(document.id)}
                onChange={(event) => setSources(event.target.checked ? [...sources, document.id] : sources.filter((id) => id !== document.id))} />
              {document.name}
            </label>) : <Link className="text-primary underline" href="/study">Add study materials</Link>}
          </fieldset>
          <p role="status" className="text-sm text-muted-foreground">{sources.length ? "Selected sources · " + library.documents.filter((item) => sources.includes(item.id)).map((item) => item.name).join(", ") : "No document selected"}</p>
          <button className="action justify-self-start" disabled={Boolean(activity)}>Ask tutor</button>
        </form>
      </section>}
      </div>
    </>}
    <dialog ref={dialog} aria-labelledby="delete-tutor-title"
      className="assessment-dialog surface m-auto w-[calc(100%-2rem)] max-w-md p-6 text-foreground"
      onClose={() => deleteButton.current?.focus()}>
      <h2 id="delete-tutor-title" className="text-xl font-bold">Delete this conversation?</h2>
      <p className="my-4">Its questions and answers will be removed from your conversation history.</p>
      <div className="flex flex-wrap gap-2">
        <button className="control" onClick={() => dialog.current?.close()}>Keep conversation</button>
        <button className="action" onClick={remove}>Delete conversation permanently</button>
      </div>
    </dialog>
  </>;
}