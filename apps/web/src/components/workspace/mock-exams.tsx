"use client";

import { VoiceNarration } from "./voice-controls";

import { GuideLine } from "./guide-line";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { classroomApi } from "@/lib/classroom-api";
import { StudyRequestError, studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Attempt = components["schemas"]["MockExamView"];
type Brief = components["schemas"]["MockExamBrief"];
type Setup = components["schemas"]["MockExamSetup"];
type Topic = components["schemas"]["TopicView"];

const collection = "/api/classroom/study/mock-exams";
const initial: Setup = { topics: [], difficulty: "mixed", questions: 4, minutes: 15 };

function formatTime(seconds: number) {
  return Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
}

export function MockExams() {
  const results = useRef<HTMLHeadingElement>(null);
  const [topics, setTopics] = useState<Topic[]>();
  const [history, setHistory] = useState<Brief[]>();
  const [attempt, setAttempt] = useState<Attempt>();
  const [setup, setSetup] = useState(initial);
  const [index, setIndex] = useState(0);
  const [savingAnswer, setSavingAnswer] = useState(false);
  const [busy, setBusy] = useState(false);
  const [missedOnly, setMissedOnly] = useState(false);
  const [seconds, setSeconds] = useState<number>();
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const operation = useRef<AbortController>(null);
  const receipt = useRef<{ signature: string; key: string }>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const launch = useRef<HTMLButtonElement>(null);
  const questionHeading = useRef<HTMLLegendElement>(null);
  const question = attempt?.questions[index];
  const changingQuestion = useRef(false);
  useEffect(() => {
    if (!changingQuestion.current) return;
    changingQuestion.current = false;
    questionHeading.current?.focus();
  }, [index]);

  useEffect(() => {
    const abort = new AbortController();
    void Promise.all([classroomApi.topics(abort.signal), studyRequest<Brief[]>(collection, { signal: abort.signal })])
      .then(([catalog, rows]) => {
        if (!abort.signal.aborted) { setTopics(catalog); setHistory(rows); }
      }, () => {
        if (!abort.signal.aborted) setError("Could not load timed mock examinations.");
      });
    return () => { abort.abort(); operation.current?.abort(); };
  }, []);

  useEffect(() => {
    if (attempt?.status !== "active") { dialog.current?.close(); return; }
    const start = performance.now();
    const abort = new AbortController();
    const interval = window.setInterval(() => {
      const remaining = Math.max(0, attempt.seconds_remaining - Math.floor((performance.now() - start) / 1000));
      setSeconds(remaining);
      if (remaining > 0 || operation.current) return;
      window.clearInterval(interval);
      void studyRequest<Attempt>(collection + "/" + attempt.id, { signal: abort.signal })
        .then((value) => {
          if (!abort.signal.aborted) { setSeconds(value.seconds_remaining); setAttempt(value); }
        }, () => {
          if (!abort.signal.aborted) setError("Could not check the deadline. Reload the exam.");
        });
    }, 500);
    return () => { window.clearInterval(interval); abort.abort(); };
  }, [attempt]);

  async function request(path: string, body?: object, status = "", resetQuestion = false) {
    if (operation.current) return;
    const controller = new AbortController();
    operation.current = controller;
    setSavingAnswer(path.endsWith("/answers"));
    setBusy(true); setError(""); setNotice("");
    const payload = body && JSON.stringify(body);
    const signature = path + (payload ?? "");
    if (receipt.current?.signature !== signature) receipt.current = { signature, key: crypto.randomUUID() };
    try {
      const loaded = await studyRequest<Attempt>(path, body ? {
        method: "POST", body: payload, signal: controller.signal,
        headers: { "Content-Type": "application/json", "Idempotency-Key": receipt.current.key },
      } : { signal: controller.signal });
      if (controller.signal.aborted) return;
      receipt.current = null;
      setAttempt(loaded);
      setSeconds(loaded.seconds_remaining);
      setHistory((rows) => [loaded, ...(rows ?? []).filter((item) => item.id !== loaded.id)]);
      if (resetQuestion) { setIndex(0); setMissedOnly(false); }
      if (status && loaded.status !== "expired") setNotice(status);
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof StudyRequestError && failure.status === 409
        ? "This attempt or selection has changed. Reload the exam or resume the active attempt."
        : "Could not confirm this request. Check the selection and try again.");
    } finally {
      operation.current = null;
      if (!controller.signal.aborted) { setSavingAnswer(false); setBusy(false); }
    }
  }

  useEffect(() => { if (attempt?.score) results.current?.focus(); }, [attempt]);

  const active = attempt?.status === "active";
  const noTime = seconds === 0;
  // Keep the visible timer accurate without announcing every tick.
  const timeNotice = seconds == null ? "" : seconds <= 0 ? "Checking the exam deadline."
    : seconds <= 30 ? "30 seconds or less remaining."
    : seconds <= 60 ? "One minute or less remaining."
    : seconds <= 300 ? "Five minutes or less remaining." : "";
  const topicLabel = (id: string) => topics?.find((topic) => topic.id === id)?.label ?? id;

  return <>
    <header className="grid gap-2">
      <h1 className="text-4xl font-bold tracking-tight">Timed mock examinations</h1>
      <GuideLine feedback={Boolean(attempt?.score)} state={active ? "paused" : attempt ? "reviewing" : "idle"}>
      {active ? "Timed exam · guidance paused" : attempt ? "Review your recorded answers" : "Exam setup"}
    </GuideLine>
      <p className="text-muted-foreground">The timer starts when your attempt is saved. Answers are graded after submission or expiry.</p>
      <Link href="/classroom" className="underline">Open classroom practice</Link>
    </header>
    {error && <p role="alert">{error}</p>}
    <p role="status">{savingAnswer ? "Saving answer… Waiting for confirmation." : notice}</p>
    {!active && <form className="surface revision-panel grid gap-3 p-5" onSubmit={(event) => {
      event.preventDefault(); void request(collection, setup, "Exam started.", true);
    }}>
      <h2 className="text-xl font-semibold">New timed exam</h2>
      <fieldset className="grid gap-2"><legend className="font-semibold">Topics</legend>
        {topics?.map((topic) => <label key={topic.id} className="flex gap-2">
          <input type="checkbox" checked={setup.topics.includes(topic.id)} onChange={() =>
            setSetup({ ...setup, topics: setup.topics.includes(topic.id)
              ? setup.topics.filter((id) => id !== topic.id) : [...setup.topics, topic.id] })} />
          {topic.label}
        </label>)}
      </fieldset>
      <label htmlFor="mock-difficulty">Difficulty</label>
      <select id="mock-difficulty" className="field" value={setup.difficulty} onChange={(event) =>
        setSetup({ ...setup, difficulty: event.target.value as Setup["difficulty"] })}>
        <option value="mixed">Mixed</option>
        <option value="foundation">Foundation</option>
        <option value="applied">Applied</option>
      </select>
      <label htmlFor="mock-count">Question count</label>
      <input id="mock-count" className="field w-28" type="number" min={1} max={12} required
        value={setup.questions || ""} onChange={(event) => setSetup({ ...setup, questions: Number(event.target.value) })} />
      <label htmlFor="mock-duration">Time limit in minutes</label>
      <input id="mock-duration" aria-describedby="mock-time-help" className="field w-28" type="number" min={5} max={90} required
        value={setup.minutes || ""} onChange={(event) => setSetup({ ...setup, minutes: Number(event.target.value) })} />
      <p id="mock-time-help" className="revision-hint">Choose 5 to 90 minutes before starting. The clock continues if you leave or change guides.</p>
      {!setup.topics.length && <p className="revision-hint">Choose at least one topic.</p>}
      <button className="action justify-self-start" disabled={busy || !setup.topics.length ||
        Boolean(history?.some((row) => row.status === "active"))}>Start timed exam</button>
    </form>}
    {!active && <section className="surface grid gap-3 p-5" aria-labelledby="mock-history">
      <h2 id="mock-history" className="text-xl font-semibold">Your exam attempts</h2>
      {!history && !error && <p role="status">Loading attempts.</p>}
      {history?.length === 0 && <p>No exam attempts yet.</p>}
      {history?.map((row) => <div className="flex flex-wrap items-center justify-between gap-2" key={row.id}>
        <p>{row.setup.topics.map(topicLabel).join(", ")} · {new Date(row.started_at).toLocaleString()}</p>
        <button type="button" className="control" disabled={busy} onClick={() =>
          void request(collection + "/" + row.id, undefined, "", true)}>
          {row.status === "active" ? "Resume exam" : "View exam results"}
        </button>
      </div>)}
    </section>}
    <p className="sr-only" role="status" aria-atomic="true">{active ? timeNotice : ""}</p>
    {attempt && active && question && <section className="surface grid min-w-0 gap-3 p-5" aria-labelledby="mock-active">
      <h2 id="mock-active" className="text-xl font-semibold">Exam in progress</h2>
      <div className="revision-session flex flex-wrap items-center justify-between gap-3">
      <p className="text-xl font-bold tabular-nums" role="timer" aria-label="Time remaining">Time remaining {formatTime(seconds ?? attempt.seconds_remaining)}</p>
      <p>{Object.keys(attempt.answers).length} of {attempt.questions.length} answers saved</p>
      </div>
      <progress className="w-full accent-primary" aria-label="Saved exam answers" value={Object.keys(attempt.answers).length} max={attempt.questions.length} />
      <p className="text-sm">A check mark means saved. Only confirmed answers count at expiry.</p>
      <button type="button" className="control justify-self-start" disabled={busy}
        onClick={() => void request(collection + "/" + attempt.id)}>Reload exam</button>
      <nav aria-label="Exam questions" className="flex flex-wrap gap-2">
        {attempt.questions.map((item, i) => <button type="button" className="control"
          key={item.id} aria-description={attempt.answers[item.id] ? "Answer saved" : "Unanswered"} aria-pressed={index === i} aria-label={"Exam question " + (i + 1)}
          onClick={() => {
            if (index === i) questionHeading.current?.focus();
            else { changingQuestion.current = true; setIndex(i); }
          }}>{i + 1}{attempt.answers[item.id] && <span aria-hidden="true"> ✓</span>}</button>)}
      </nav>
      <fieldset className="revision-panel grid gap-2" disabled={busy || noTime}>
        <legend ref={questionHeading} tabIndex={-1} className="font-semibold">{question.prompt}</legend>
        {question.options.map((option) => <label className="flex gap-2" key={option.id}>
          <input type="radio" name={"exam-" + question.id} checked={attempt.answers[question.id] === option.id}
            onChange={() => void request(collection + "/" + attempt.id + "/answers", {
              revision: attempt.revision, answers: { ...attempt.answers, [question.id]: option.id },
            }, "Answer saved.")} />
          {option.text}
        </label>)}
      </fieldset>
      <button type="button" ref={launch} className="action justify-self-start" disabled={busy || noTime}
        onClick={() => dialog.current?.showModal()}>Review exam submission</button>
      <dialog ref={dialog} className="surface m-auto max-w-sm p-5 backdrop:bg-black/50"
        aria-labelledby="submit-exam" aria-describedby="unanswered-count" onClose={() => launch.current?.focus()}>
        <form className="grid gap-3" onSubmit={(event) => {
          event.preventDefault(); dialog.current?.close();
          void request(collection + "/" + attempt.id + "/submit", {
            revision: attempt.revision, answers: attempt.answers,
          }, "Exam submitted.");
        }}>
          <h3 id="submit-exam" className="text-lg font-semibold">Submit timed exam?</h3>
          <GuideLine state="paused">Timed exam · guidance paused</GuideLine>
          <p id="unanswered-count">{attempt.questions.length - Object.keys(attempt.answers).length} questions unanswered.</p>
          <button type="button" className="control" onClick={() => dialog.current?.close()}>Keep working</button>
          <button className="action">Submit timed exam</button>
        </form>
      </dialog>
    </section>}
    {attempt?.score && <section className="surface grid gap-3 p-5" aria-labelledby="mock-results">
      <h2 tabIndex={-1} ref={results} id="mock-results" className="text-xl font-semibold">Timed exam results</h2>
      {attempt.status === "expired" && <p>Time expired. Your saved answers were graded.</p>}
      <p className="study-kicker">Scored attempt · Fixed question set</p>
      <p className="revision-hint">{attempt.score.correct} of {attempt.questions.length} correct · {attempt.score.incorrect} incorrect · {attempt.score.unanswered} unanswered</p>
      <p>Time spent {formatTime(attempt.score.seconds_spent)}</p>
      <h3 className="font-semibold">Topic results</h3>
      <p className="text-sm text-muted-foreground">These results describe this exam only. Recall ratings and classroom observations are separate.</p>
      <ul className="grid gap-3">{attempt.score.topics.map((item) => <li key={item.topic}>
        {topicLabel(item.topic)} · {item.correct}/{item.total}
        <progress className="block w-full accent-primary" aria-label={topicLabel(item.topic) + " correct answers"} max={item.total} value={item.correct} />
      </li>)}</ul>
      {attempt.score.topics.filter((topic) => topic.correct < topic.total).map((topic) => <p key={topic.topic}>
        Revisit {topicLabel(topic.topic)}. You missed {topic.total - topic.correct} of {topic.total} questions on this attempt.{" "}
        <Link href={"/classroom#topic-" + encodeURIComponent(topic.topic)} className="underline">Practice {topicLabel(topic.topic)}</Link>
      </p>)}
      <nav aria-label="Exam revision" className="flex flex-wrap gap-3">
        <Link href="/flashcards" className="underline">Open flashcards and revision</Link>
      </nav>
      <h3 className="font-semibold">Review your answers</h3>
      <label className="flex gap-2"><input type="checkbox" checked={missedOnly}
        onChange={(event) => setMissedOnly(event.target.checked)} />Show only incorrect and unanswered questions</label>
      {missedOnly && attempt.score.correct === attempt.questions.length && <p>All questions answered correctly.</p>}
      <ol className="grid gap-3">
        {attempt.questions.map((item, i) => {
          const result = attempt.score?.outcomes.find((outcome) => outcome.question === item.id);
          if (!result || (missedOnly && result.selected === result.correct)) return null;
          const label = (id: string | null) => item.options.find((option) => option.id === id)?.text;
          const verdict = !result.selected ? "Unanswered" : result.selected === result.correct ? "Correct" : "Incorrect";
          return <li key={item.id} className="grid gap-1 rounded-md border border-border p-3">
            <h4 className="font-semibold">Question {i + 1} · {verdict}</h4>
            <p>{topicLabel(item.topic)}</p>
            <p>{item.prompt}</p>
            <p>Your answer: {label(result.selected) ?? "Unanswered"}</p>
            <p>Correct answer: {label(result.correct)}</p>
            <p>{result.explanation}</p>
            <VoiceNarration label="Read exam feedback" text={result.explanation} role="tracker" />
          </li>;
        })}
      </ol>
    </section>}
  </>;
}
