"use client";

import { GuideLine } from "./guide-line";

import Link from "next/link";
import { useEffect, useLayoutEffect, useRef, useState, type FormEvent } from "react";

import { AgentLabel } from "@/components/workspace/content";
import { ClassroomApiError, classroomApi } from "@/lib/classroom-api";
import type { components } from "@/types/api.generated";

type Schema = components["schemas"];
type Detail = Schema["LessonDetail"];
type Choice = Schema["OptionId"];
type Intent = { key: string; body: Schema["SubmissionBody"] };
const choices = new Set<Choice>(["A", "B", "C", "D"]);

export function Assessment({ lesson, onSnapshot, onAccept, focused, toggleFocus }: {
  focused: boolean;
  toggleFocus: () => void;
  lesson: Detail;
  onSnapshot: (snapshot: Detail) => void;
  onAccept: (ack: Schema["SubmissionAck"]) => void;
}) {
  const questions = lesson.content?.questions ?? [];
  const gate = lesson.gate_token;
  const valid = Boolean(gate) && questions.length === 3 &&
    new Set(questions.map((question) => question.question_id)).size === 3 &&
    questions.every(({ options }) => options.length === 4 &&
      new Set(options.map(({ choice }) => choice)).size === 4 &&
      options.every(({ choice }) => choices.has(choice)));
  const [answers, setAnswers] = useState<Map<string, Choice>>(() => new Map());
  const [index, setIndex] = useState(0);
  const [message, setMessage] = useState("");
  const [phase, setPhase] = useState<"editing" | "sending" | "uncertain" | "conflict" | "session">("editing");
  const intent = useRef<Intent | null>(null);
  const active = useRef<AbortController | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const review = useRef<HTMLButtonElement>(null);
  const legend = useRef<HTMLLegendElement>(null);
  const moveFocus = useRef(false);

  useLayoutEffect(() => {
    if (!moveFocus.current) return;
    moveFocus.current = false;
    legend.current?.focus();
  }, [index]);

  useEffect(() => () => active.current?.abort(), []);

  const question = questions[index];
  const answered = questions.filter(({ question_id }) => answers.has(question_id)).length;
  const editable = phase === "editing";
  const busy = phase === "sending";

  function navigate(target: number) {
    if (target === index) {
      legend.current?.focus();
      return;
    }
    moveFocus.current = true;
    setIndex(target);
  }

  function confirm(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!valid || !editable || active.current) return;
    const first = questions.findIndex(({ question_id }) => !choices.has(answers.get(question_id)!));
    if (first !== -1) {
      setMessage("Choose an answer for every question. Focus moved to the first unanswered question.");
      navigate(first);
      return;
    }
    setMessage("");
    dialog.current?.showModal();
  }

  async function transmit(reconcile: boolean) {
    if (!valid || !gate || active.current || (!reconcile && !editable)) return;
    const controller = new AbortController();
    active.current = controller;
    const signal = controller.signal;
    if (!intent.current) {
      const entries = questions.map(({ question_id }) => ({
        question_id, choice: answers.get(question_id),
      }));
      if (entries.some(({ choice }) => !choice || !choices.has(choice))) {
        active.current = null;
        return;
      }
      intent.current = { key: crypto.randomUUID(), body: {
        gate_token: gate,
        answers: entries.map(({ question_id, choice }) => ({ question_id, choice: choice! })),
      } };
    }
    const submission = intent.current;
    setPhase("sending");
    setMessage("");
    dialog.current?.close();
    try {
      if (reconcile) {
        const latest = await classroomApi.lesson(lesson.lesson_id, signal);
        signal.throwIfAborted();
        if (latest.lesson_id !== lesson.lesson_id) throw new Error("Unexpected lesson");
        onSnapshot(latest);
        if (latest.status !== "awaiting_answers" || latest.gate_token !== submission.body.gate_token) return;
        if (latest.submission_id) {
          setPhase("conflict");
          setMessage("A submission is already recorded. Reload this lesson to check the result.");
          return;
        }
        const currentIds = new Set(latest.content?.questions.map(({ question_id }) => question_id));
        if (currentIds.size !== 3 || !submission.body.answers.every(({ question_id }) => currentIds.has(question_id))) {
          setPhase("conflict");
          setMessage("The assessment changed. Refresh the page to load the current questions.");
          return;
        }
      }
      const ack = await classroomApi.submit(lesson.lesson_id, submission.body, submission.key, signal);
      signal.throwIfAborted();
      onAccept(ack);
    } catch (error) {
      if (signal.aborted) return;
      if (error instanceof ClassroomApiError && error.status === 409) {
        setPhase("conflict");
        const copy = error.code === "invalid_gate" || error.code === "gate_expired" || error.code === "stale_epoch"
          ? "The assessment window changed or expired. The latest lesson state takes precedence."
          : "The submission conflicted with the current lesson. Your answers have been kept on this page.";
        setMessage(copy);
        try {
          const latest = await classroomApi.lesson(lesson.lesson_id, signal);
          signal.throwIfAborted();
          if (latest.lesson_id === lesson.lesson_id) onSnapshot(latest);
        } catch (refreshError) {
          if (!signal.aborted && refreshError instanceof ClassroomApiError && refreshError.status === 401) {
            setPhase("session");
            setMessage("Your session expired. Sign in to check the latest assessment.");
          }
        }
      } else if (error instanceof ClassroomApiError && error.status === 401) {
        setPhase("session");
        setMessage("Your session expired. Sign in to check the latest assessment.");
      } else if (error instanceof ClassroomApiError && [403, 404].includes(error.status)) {
        setPhase("conflict");
        setMessage("This assessment is no longer available to your account.");
      } else {
        setPhase("uncertain");
        setMessage("The submission was not confirmed. Check its status before retrying the same answers.");
      }
    } finally {
      if (active.current === controller) active.current = null;
    }
  }

  return <section id="practice" tabIndex={-1} className="surface grid gap-4 p-5 sm:p-7">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <AgentLabel role="quiz" />
      <button type="button" className="control" aria-pressed={focused} onClick={toggleFocus}>
        {focused ? "Return to lesson" : "Focus on practice"}
      </button>
    </div>
    <h2 className="text-2xl font-bold">Practice assessment</h2>
    <p className="text-sm text-muted-foreground">Unsubmitted choices stay on this page only. Reloading or leaving can discard them. Accepted answers are final.</p>
    {lesson.content?.includes_targeted_retest && <p className="text-sm text-muted-foreground">Includes a review question from previous practice.</p>}
    {!valid || !question ? <p role="status">This assessment is unavailable. Refresh the lesson to check its current state.</p> : <>
      <nav aria-label="Assessment questions" className="flex flex-wrap gap-2">
        {questions.map(({ question_id }, i) => <button className="control" type="button" key={question_id}
          aria-current={index === i ? "step" : undefined} onClick={() => navigate(i)}
          aria-label={`Question ${i + 1}, ${answers.has(question_id) ? "answered" : "unanswered"}`}>
          <span aria-hidden="true">{i + 1} {answers.has(question_id) ? "✓" : "○"}</span>
        </button>)}
      </nav>
      <label className="grid gap-1 text-sm font-semibold">Answered {answered} of {questions.length}
        <progress className="w-full accent-primary" value={answered} max={questions.length} />
      </label>
      <form onSubmit={confirm} className="grid gap-4">
        <fieldset aria-describedby={message ? "practice-message" : undefined} disabled={!editable} className="min-w-0">
          <legend aria-describedby={message ? "practice-message" : undefined} ref={legend} tabIndex={-1} className="mb-3 max-w-full break-words font-semibold">
            Question {index + 1}. {question.prompt}
          </legend>
          <div className="grid gap-2">
            {question.options.map(({ choice, label }) => <label key={choice}
              className="assessment-option flex min-h-12 cursor-pointer items-start gap-3 rounded-xl border border-border p-3">
              <input className="mt-1 h-5 w-5 shrink-0 accent-primary" type="radio" name={question.question_id}
                checked={answers.get(question.question_id) === choice}
                onChange={() => { setAnswers(new Map(answers).set(question.question_id, choice)); setMessage(""); }} />
              <span className="min-w-0 break-words">{choice}. {label}</span>
            </label>)}
          </div>
        </fieldset>
        {message && <p id="practice-message" role="alert" className="text-sm text-primary">{message}</p>}
        {busy && <p role="status">Sending answers…</p>}
        <div className="flex flex-wrap gap-2">
          {index > 0 && <button className="control" type="button" onClick={() => navigate(index - 1)}>Previous</button>}
          {index < questions.length - 1 && <button className="control" type="button" onClick={() => navigate(index + 1)}>Next question</button>}
          {editable && <button className="action" type="submit" ref={review}>Review submission</button>}
          {phase === "uncertain" && <button className="action" type="button" onClick={() => void transmit(true)}>Check submission and retry</button>}
          {phase === "session" && <Link className="action" href={"/auth/login?next=" + encodeURIComponent("/classroom/" + lesson.lesson_id)}>Sign in</Link>}
        </div>
      </form>
      <dialog ref={dialog} aria-labelledby="submit-title" className="assessment-dialog surface m-auto w-[calc(100%-2rem)] max-w-md p-6 text-foreground"
        onClose={() => { if (!active.current) review.current?.focus(); }}>
        <h3 id="submit-title" className="text-xl font-bold">Submit your answers?</h3>
        <GuideLine state="questioning">Practice submission</GuideLine>
        <p className="my-4 text-muted-foreground">Once accepted, your answers are final.</p>
        <ol className="mb-4 grid gap-3">
          {questions.map((item, i) => {
            const choice = answers.get(item.question_id);
            return <li key={item.question_id}><strong>{i + 1}. {item.prompt}</strong>
              <p>{choice}. {item.options.find(option => option.choice === choice)?.label}</p>
            </li>;
          })}
        </ol>
        <div className="flex flex-wrap gap-2">
          <button className="control" type="button" onClick={() => dialog.current?.close()}>Keep reviewing</button>
          <button className="action" type="button" onClick={() => void transmit(false)}>Submit answers</button>
        </div>
      </dialog>
    </>}
  </section>;
}
