"use client";

import { GuideLine } from "./guide-line";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { classroomApi } from "@/lib/classroom-api";
import { studyApi, studyRequest, type StudyDocument } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Batch = components["schemas"]["CardGenerationView"];
type Draft = components["schemas"]["ReviewCard"];
type Card = components["schemas"]["CardView"];
type Content = components["schemas"]["CardContent"];
type Lesson = components["schemas"]["LessonSummary"];

const topics = [
  ["electric-circuits", "Electric circuits"],
  ["ohms-law", "Ohm's law"],
  ["electric-power", "Electric power"],
] as const;

function CardDraft({ batchId, draft, busy, decide }: {
  batchId: string;
  draft: Draft;
  busy: boolean;
  decide: (content?: Content) => void;
}) {
  const [content, setContent] = useState(draft.content);
  if (!content || draft.state !== "draft") return null;
  return <form data-testid={"draft-" + batchId + "-" + draft.index} className="grid min-w-0 gap-2 rounded-lg border border-border p-3"
    onSubmit={(event) => { event.preventDefault(); decide(content); }}>
    <p className="text-sm text-muted-foreground">Draft {draft.index + 1} · Source excerpt {draft.evidence}</p>
    {draft.citation && <Link className="underline"
      href={`/study?document=${draft.citation.document_id}&page=${draft.citation.page}`}>
      Open source page {draft.citation.page}
    </Link>}
    <label className="grid gap-1">Draft prompt
      <textarea className="field w-full" required maxLength={500} value={content.prompt}
        onChange={(event) => setContent({ ...content, prompt: event.target.value })} />
    </label>
    <label className="grid gap-1">Draft answer
      <textarea className="field w-full" required maxLength={1800} value={content.answer}
        onChange={(event) => setContent({ ...content, answer: event.target.value })} />
    </label>
    <section className="flex flex-wrap gap-2">
      <button className="control" disabled={busy || !content.prompt.trim() || !content.answer.trim()
        || (content.kind === "cloze" && content.prompt.split("[...]").length !== 2)}>
        Accept draft
      </button>
      <button type="button" className="control" disabled={busy} onClick={() => decide()}>Reject draft</button>
    </section>
  </form>;
}

export function CardGeneration({ path, disabled, onAccepted }: {
  path: string;
  disabled: boolean;
  onAccepted: (card: Card) => void;
}) {
  const [batches, setBatches] = useState<Batch[]>([]);
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [documents, setDocuments] = useState<StudyDocument[]>([]);
  const [notes, setNotes] = useState<components["schemas"]["NoteSummary"][]>([]);
  const [note, setNote] = useState<components["schemas"]["NoteView"]>();
  const [focus, setFocus] = useState("");
  const [documentError, setDocumentError] = useState(false);
  const [lessonError, setLessonError] = useState(false);
  const [kind, setKind] = useState<"topic" | "lesson" | "documents" | "note" | "mistake" | "misconception">("topic");
  const [source, setSource] = useState<string>(topics[0][0]);
  const [question, setQuestion] = useState("");
  const [assessment, setAssessment] = useState<components["schemas"]["LessonDetail"]>();
  const [assessmentError, setAssessmentError] = useState(false);
  const assessmentSource = kind === "mistake" || kind === "misconception";
  const eligible = assessment?.lesson_id === source
    ? assessment.score?.questions?.filter((item) =>
      !item.is_correct && (kind === "mistake" || item.possible_misconception)) ?? []
    : [];
  const selectedQuestion = eligible.some((item) => item.question_id === question);
  const [count, setCount] = useState(3);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [refresh, setRefresh] = useState(0);
  const sourceChanged = useRef(false);
  const operation = useRef<AbortController>(null);
  const readVersion = useRef(0);
  const receipt = useRef<{ body: string; key: string }>(null);
  const pending = batches.some((batch) => batch.state === "queued" || batch.state === "running");

  useEffect(() => {
    const abort = new AbortController();
    void classroomApi.history({ limit: 50 }, abort.signal).then(
      ({ items }) => { if (!abort.signal.aborted) setLessons(items.filter((item) => item.status === "completed")); },
      () => { if (!abort.signal.aborted) setLessonError(true); },
    );
    const query = new URLSearchParams(location.search);
    const fileId = query.get("document");
    const noteId = query.get("note");
    void studyApi.list(abort.signal).then(
      (rows) => {
        if (abort.signal.aborted) return;
        const ready = rows.filter((row) => row.status === "ready");
        setDocuments(ready);
        if (!sourceChanged.current && fileId && !noteId && ready.some((row) => row.id === fileId)) {
          setKind("documents");
          setSource(fileId);
        } else if (!sourceChanged.current && fileId && !noteId) {
          setError("Source unavailable. Reopen your library and choose a ready document.");
        }
      },
      () => { if (!abort.signal.aborted) setDocumentError(true); },
    );
    void studyRequest<components["schemas"]["NoteSummary"][]>("/api/classroom/study/notes", { signal: abort.signal })
      .then((rows) => {
        if (abort.signal.aborted) return;
        setNotes(rows);
        if (!sourceChanged.current && noteId && !fileId && rows.some((row) => row.id === noteId)) {
          setKind("note");
          setSource(noteId);
        }
      }, () => {
        if (!abort.signal.aborted) setError("Could not load study notes.");
      });
    return () => { abort.abort(); operation.current?.abort(); };
  }, []);

  useEffect(() => {
    const abort = new AbortController();
    let timer: ReturnType<typeof setTimeout> | undefined;
    async function load() {
      try {
        const version = readVersion.current;
        const rows = await studyRequest<Batch[]>(path, { signal: abort.signal });
        if (abort.signal.aborted || version !== readVersion.current) return;
        setBatches(rows);
        if (rows.some((row) => row.state === "queued" || row.state === "running")) {
          timer = setTimeout(() => void load(), 2000);
        }
      } catch {
        if (!abort.signal.aborted) setError("Could not load flashcard drafts.");
      }
    }
    void load();
    return () => { abort.abort(); clearTimeout(timer); };
  }, [path, refresh]);

  useEffect(() => {
    if (kind !== "note" || !source) return;
    const abort = new AbortController();
    void studyRequest<components["schemas"]["NoteView"]>("/api/classroom/study/notes/" + source, { signal: abort.signal })
      .then((row) => { if (!abort.signal.aborted) setNote(row); }, () => {
        if (!abort.signal.aborted) setError("Could not open the selected note.");
      });
    return () => abort.abort();
  }, [kind, source, refresh]);

  useEffect(() => {
    if (!assessmentSource || !source) return;
    const abort = new AbortController();
    void classroomApi.lesson(source, abort.signal).then(
      (row) => { if (!abort.signal.aborted) setAssessment(row); },
      () => { if (!abort.signal.aborted) setAssessmentError(true); },
    );
    return () => abort.abort();
  }, [assessmentSource, source]);

  async function run<T>(url: string, value: object, finished: (result: T) => void) {
    if (operation.current) return;
    const abort = new AbortController();
    operation.current = abort;
    setError("");
    setNotice("");
    setBusy(true);
    const body = JSON.stringify(value);
    const signature = url + body;
    if (receipt.current?.body !== signature) receipt.current = { body: signature, key: crypto.randomUUID() };
    try {
      const result = await studyRequest<T>(url, {
        method: "POST", body, signal: abort.signal,
        headers: { "Content-Type": "application/json", "Idempotency-Key": receipt.current.key },
      });
      if (!abort.signal.aborted) {
        ++readVersion.current;
        receipt.current = null;
        finished(result);
        setRefresh((version) => version + 1);
      }
    } catch (failure) {
      if (!abort.signal.aborted) setError(failure instanceof Error ? failure.message : "Could not update drafts.");
    } finally {
      operation.current = null;
      if (!abort.signal.aborted) setBusy(false);
    }
  }

  return <section className="grid min-w-0 gap-3 border-t border-border pt-4" aria-labelledby="card-generation">
    <h3 id="card-generation" className="text-lg font-semibold">Generate flashcard drafts</h3>
    <GuideLine state={busy ? "pending" : "reviewing"}>
      {busy ? "Updating drafts" : kind === "misconception" ? "Check the tentative interpretation against its source"
        : kind === "mistake" ? "Review the recorded incorrect answer" : "Draft review"}
    </GuideLine>
    <p className="revision-hint">Review each draft against its source. Edit before accepting or reject it. Only accepted cards join this deck.</p>
    <form className="grid gap-2" onSubmit={(event) => {
      event.preventDefault();
      if (kind === "note" && note?.id !== source) return;
      if (assessmentSource && !selectedQuestion) return;
      const input = assessmentSource ? { kind, lesson: source, question }
        : kind === "topic" ? { kind, topic: source }
        : kind === "lesson" ? { kind, lesson: source } : kind === "note" ? { kind, note: source, revision: note?.revision } : { kind, documents: [source], focus };
      void run<Batch>(path, { source: input, count }, (batch) => {
        setBatches((rows) => [batch, ...rows.filter((row) => row.id !== batch.id)]);
        setNotice("Flashcard generation queued.");
      });
    }}>
      <label htmlFor="generation-kind">Source type</label>
      <select id="generation-kind" className="field" value={kind}
        onChange={(event) => {
          const next = event.target.value as typeof kind;
          sourceChanged.current = true;
          setKind(next);
          setAssessment(undefined);
          setAssessmentError(false);
          setQuestion("");
          setSource(next === "topic" ? topics[0][0] : "");
        }}>
        <option value="topic">Reviewed topic</option>
        <option value="lesson">Completed lesson</option>
        <option value="documents">Private study document</option>
        <option value="note">Owned study note</option>
        <option value="mistake">Verified assessment mistake</option>
        <option value="misconception">Tentative misconception</option>
      </select>
      {(kind === "lesson" || assessmentSource) && lessonError && <p role="status">Could not load completed lessons.</p>}
      {kind === "documents" && documentError && <p role="status">Could not load study documents.</p>}
      <label htmlFor="generation-source">Source</label>
      <select id="generation-source" className="field" required value={source}
        onChange={(event) => {
          sourceChanged.current = true;
          setSource(event.target.value);
          setAssessment(undefined);
          setAssessmentError(false);
          setQuestion("");
        }}>
        {kind !== "topic" && <option value="">Choose a source</option>}
        {kind === "topic" ? topics.map(([id, label]) => <option key={id} value={id}>{label}</option>)
          : kind === "lesson" || assessmentSource ? lessons.map((lesson) => <option key={lesson.lesson_id} value={lesson.lesson_id}>
            {lesson.topic_id} ({lesson.created_at.slice(0, 10)})
          </option>) : kind === "note" ? notes.map((row) => <option key={row.id} value={row.id}>{row.title}</option>)
          : documents.map((document) => <option key={document.id} value={document.id}>{document.name}</option>)}
      </select>
      {assessmentSource && source && <>
        {assessmentError ? <p role="alert">Could not load assessment evidence.</p>
          : assessment?.lesson_id !== source ? <p role="status">Loading assessment evidence.</p>
          : eligible.length === 0 ? <p role="status">No eligible assessment evidence.</p>
          : <>
            <label htmlFor="generation-question">Incorrect question</label>
            <select id="generation-question" className="field" required value={question}
              onChange={(event) => setQuestion(event.target.value)}>
              <option value="">Choose a question</option>
              {eligible.map((item) => <option key={item.question_id} value={item.question_id}>
                {assessment.content?.questions.find((row) => row.question_id === item.question_id)?.prompt}
              </option>)}
            </select>
          </>}
        {kind === "misconception" && <p className="text-sm text-muted-foreground">
          A possible misconception is an inference from an incorrect answer.
        </p>}
      </>}
      {kind === "documents" && <>
        <label htmlFor="generation-focus">Passage search terms</label>
        <input id="generation-focus" className="field" required maxLength={500} value={focus}
          onChange={(event) => setFocus(event.target.value)} />
      </>}
      {kind === "documents" && source && <p className="study-kicker">Selected document · {documents.find((item) => item.id === source)?.name ?? "Unavailable"}</p>}
      {kind === "note" && note?.id === source && <p className="study-kicker">Selected note · {note.title} · Revision {note.revision}</p>}
      <label htmlFor="generation-count">Maximum cards</label>
      <input id="generation-count" className="field w-24" type="number" min={1} max={6} required
        value={count || ""} onChange={(event) => setCount(Number(event.target.value))} />
      <button className="action justify-self-start" disabled={disabled || busy || pending || !source || (assessmentSource && !selectedQuestion) || (kind === "note" && note?.id !== source)}>
        Generate drafts
      </button>
    </form>
    {pending && <p role="status">Flashcard drafts are processing.</p>}
    {notice && <p role="status">{notice}</p>}
    {error && <section className="grid gap-2">
      <p role="alert">{error}</p>
      <button type="button" className="control justify-self-start" disabled={busy}
        onClick={() => { setError(""); setRefresh((version) => version + 1); }}>Refresh drafts</button>
    </section>}
    {batches.map((batch) => {
      const source = batch.source;
      const drafts = batch.cards.filter((card) => card.state === "draft");
      if (drafts.length === 0 && batch.state !== "failed" && batch.state !== "recovery_required") return null;
      return <section key={batch.id} className="grid min-w-0 gap-2">
        {source.kind === "lesson" || source.kind === "mistake" || source.kind === "misconception"
          ? <Link className="underline" href={"/classroom/" + source.lesson}>
            {source.kind === "mistake" ? "Source assessment mistake" : source.kind === "misconception"
              ? "Source assessment with a tentative misconception" : "Source lesson"}
          </Link>
          : source.kind === "topic" ? <p>Reviewed source · {topics.find(([id]) => id === source.topic)?.[1]}</p> : source.kind === "note" ? <p>Private study note source</p> : <p>Private document source</p>}
        {(batch.state === "failed" || batch.state === "recovery_required") && <p role="status">Draft generation could not finish. Check that the source is still available before trying again.</p>}
        {drafts.map((draft) => <CardDraft key={draft.index} batchId={batch.id} draft={draft} busy={disabled || busy}
          decide={(content) => {
            const target = path + "/" + batch.id + "/drafts/" + draft.index;
            function removeDecidedDraft() {
              setBatches((rows) => rows.map((row) => row.id === batch.id
                ? { ...row, cards: row.cards.filter((card) => card.index !== draft.index) }
                : row));
            }
            if (content) {
              void run<Card>(target + "/accept", content, (row) => {
                removeDecidedDraft();
                onAccepted(row);
                setNotice("Draft accepted.");
              });
            } else {
              void run<void>(target + "/reject", {}, () => {
                removeDecidedDraft();
                setNotice("Draft rejected.");
              });
            }
          }} />)}
      </section>;
    })}
  </section>;
}
