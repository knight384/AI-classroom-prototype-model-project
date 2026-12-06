"use client";

import Link from "next/link";
import { VoiceDictation, VoiceNarration } from "@/components/workspace/voice-controls";
import { useEffect, useRef, useState } from "react";

import { LoadingPanel } from "@/components/workspace/states";
import { pollClassroom } from "@/lib/classroom-api";
import { studyApi, StudyRequestError, type StudyDocument } from "@/lib/study-api";
import { tutorApi, type Conversation, type Transcript, type TutorJob } from "@/lib/tutor-api";

export function TutorWorkspace() {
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
    void Promise.all([tutorApi.list(controller.signal), studyApi.list(controller.signal)]).then(
      ([conversations, documents]) => {
        if (!controller.signal.aborted) setLibrary({ conversations, documents: documents.filter(({ status }) => status === "ready") });
      },
      (problem: unknown) => { if (!controller.signal.aborted) setError(problem); },
    );
    return () => controller.abort();
  }, [refresh]);

  useEffect(() => () => operation.current?.abort(), []);

  async function run(label: string, execute: (signal: AbortSignal) => Promise<void>) {
    if (operation.current) return;
    const controller = new AbortController();
    operation.current = controller;
    setError(undefined);
    setActivity(label);
    try {
      await execute(controller.signal);
    } catch (problem) {
      if (!controller.signal.aborted) setError(problem);
    } finally {
      operation.current = null;
      if (!controller.signal.aborted) setActivity("");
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
      ({ state }) => setActivity(state === "queued" ? "Tutor question queued." :
        state === "running" ? "Tutor is generating an answer." : "Loading tutor response."),
    );
    if (result.state !== "succeeded") {
      retry.current = null;
      throw new StudyRequestError(503, "The tutor could not complete this answer. You can ask again.");
    }
    return tutorApi.read(id, signal);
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
    const payload = { question: question.trim(), documents: sources };
    const body = JSON.stringify([transcript.id, payload]);
    if (retry.current?.body !== body) retry.current = { body, key: crypto.randomUUID() };
    const key = retry.current.key;
    void run("Waiting for a tutor answer…", async (signal) => {
      const accepted = await tutorApi.ask(transcript.id, payload, key, signal);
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
      <h1 className="text-4xl font-bold tracking-tight">Ask Anything</h1>
      <p className="mt-2 text-muted-foreground">Ask a study question and optionally select sources from your private library.</p>
    </header>
    {activity && <p role="status">{activity}</p>}
    {error ? <p role="alert">{error instanceof StudyRequestError ? error.message : "The request did not finish. Try again."}
      {error instanceof StudyRequestError && error.status === 401 && <> <Link className="underline" href="/auth/login">Sign in</Link></>}
    </p> : null}
    {!library ? error ? <button className="control justify-self-start" onClick={() => { setError(undefined); reload(refresh + 1); }}>Retry library</button>
      : <LoadingPanel label="Loading conversations and study materials…" /> : <>
      <section className="surface grid gap-4 p-5 sm:p-7" aria-labelledby="conversation-list">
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
      {transcript && <section className="surface grid min-w-0 gap-4 p-5 sm:p-7" aria-labelledby="tutor-transcript">
        <h2 id="tutor-transcript" className="break-words text-xl font-bold">{transcript.title}</h2>
        <button ref={deleteButton} type="button" className="control justify-self-start" disabled={Boolean(activity)} onClick={() => dialog.current?.showModal()}>Delete conversation</button>
        {!transcript.turns.length ? <p>No questions yet.</p> : <ol className="grid gap-4">
          {transcript.turns.map((turn, index) => <li key={index} className="grid gap-2 rounded-xl border border-border p-4">
            <p className="font-semibold whitespace-pre-wrap [overflow-wrap:anywhere]">{turn.question}</p>
            <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{turn.withdrawn ? "This answer was withdrawn because a source was deleted." : turn.answer}</p>
            {!turn.withdrawn && turn.answer && <VoiceNarration key={turn.answer} text={turn.answer} label="Read tutor answer" />}
            {Boolean(turn.citations?.length) && <ul className="grid gap-2" aria-label="Sources">
              {turn.citations?.map((source) => <li key={source.id} className="grid gap-1">
                <Link className="text-primary underline [overflow-wrap:anywhere]" href={`/study?document=${encodeURIComponent(source.document_id)}&page=${source.page}`}>{source.document_name} · Page {source.page}</Link>
                <blockquote className="text-sm text-muted-foreground [overflow-wrap:anywhere]">{source.text}</blockquote>
              </li>)}
            </ul>}
          </li>)}
        </ol>}
        <form className="grid gap-3" onSubmit={(event) => { event.preventDefault(); ask(); }}>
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
          <button className="action justify-self-start" disabled={Boolean(activity)}>Ask tutor</button>
        </form>
      </section>}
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