"use client";

import { VoiceNarration } from "./voice-controls";

import { GuideLine } from "./guide-line";

import dynamic from "next/dynamic";
import Link from "next/link";
import { PortraitMode } from "./portrait";
import { useContext, useEffect, useRef, useState } from "react";

import { Assessment } from "@/components/workspace/assessment";
import { AssessmentResults } from "@/components/workspace/assessment-results";
import { AgentLabel, LessonText } from "@/components/workspace/content";
import { ErrorPanel, LoadingPanel, StatusChip, lessonLabels } from "@/components/workspace/states";
import { classroomApi, pollClassroom } from "@/lib/classroom-api";
import type { components } from "@/types/api.generated";

const LessonBoard = dynamic(() => import("./lesson-board"), {
  loading: () => <p role="status">Opening board…</p>,
});
const reviewed = new Set(["electric-circuits", "ohms-law", "electric-power"]);

type Detail = components["schemas"]["LessonDetail"];
const pending = (lesson: Detail) => ["queued", "generating", "scoring"].includes(lesson.status);

export function LessonReader({ id }: { id: string }) {
  const acknowledged = useRef(false);
  const initialDelay = useRef<number | undefined>(undefined);
  const [accepted, setAccepted] = useState<components["schemas"]["SubmissionAck"] | null>(null);
  const [lesson, setLesson] = useState<Detail | null>(null);
  const [topic, setTopic] = useState<components["schemas"]["TopicView"]>();
  const {textOnly, toggle} = useContext(PortraitMode);
  const [board, setBoard] = useState(false);
  const [focus, setFocus] = useState(false);
  const practice = lesson?.status === "awaiting_answers" && !accepted;
  const canDraw = topic && topic.id === lesson?.topic_id && reviewed.has(topic.id);
  const boardButton = useRef<HTMLButtonElement>(null);

  function toggleFocus() {
    setFocus(!focus);
    requestAnimationFrame(() => document.getElementById("practice")?.focus());
  }
  const [problem, setProblem] = useState<{ error: unknown } | null>(null);
  const [round, setRound] = useState(0);
  const [retrying, setRetrying] = useState(false);
  const retryKey = useRef<string | null>(null);
  const retryLock = useRef(false);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    let topicRequested = false;
    void pollClassroom((signal) => classroomApi.lesson(id, signal),
      (snapshot) => pending(snapshot) || (acknowledged.current && snapshot.status === "awaiting_answers"), signal, (snapshot) => {
      if (signal.aborted || snapshot.lesson_id !== id) return;
      if (acknowledged.current && snapshot.status === "awaiting_answers") return;
      setLesson(snapshot);
      if (snapshot.status !== "awaiting_answers") {
        acknowledged.current = false;
        setAccepted(null);
      }
      if (!topicRequested) {
        topicRequested = true;
        void classroomApi.topics(signal).then((items) => {
          if (!signal.aborted) setTopic(items.find((item) => item.id === snapshot.topic_id));
        }).catch(() => undefined);
      }
    }, (snapshot) => snapshot.poll_after_seconds, initialDelay.current).catch((error: unknown) => { if (!signal.aborted) setProblem({ error }); });
    initialDelay.current = undefined;
    return () => controller.abort();
  }, [id, round]);

  function refresh() {
    setProblem(null);
    setRound((current) => current + 1);
  }

  async function retry() {
    if (retryLock.current || !lesson?.retry_allowed) return;
    retryLock.current = true;
    setRetrying(true);
    retryKey.current ??= crypto.randomUUID();
    try {
      const latest = await classroomApi.lesson(id);
      if (latest.lesson_id !== id) throw new Error("Unexpected lesson");
      if (latest.status !== "failed" || !latest.retry_allowed || latest.submission_id !== lesson.submission_id) {
        setLesson(latest);
        refresh();
        return;
      }
      await classroomApi.retry(id, retryKey.current);
      setLesson(null);
      refresh();
    } catch (error) {
      setProblem({ error });
    } finally {
      retryLock.current = false;
      setRetrying(false);
    }
  }

  const presentation = problem ? ["paused", "Lesson update interrupted"] as const
    : !lesson ? ["pending", "Loading lesson"] as const
    : lesson.status === "failed" ? ["error", "Lesson interrupted"] as const
    : lesson.status === "expired" ? ["unavailable", "Lesson expired"] as const
    : accepted || lesson.status === "scoring" ? ["pending", "Checking submission"] as const
    : pending(lesson) ? ["pending", "Preparing lesson"] as const
    : focus && practice ? ["questioning", "Independent practice"] as const
    : board && canDraw ? ["explaining", "Worked example"] as const
    : lesson.status === "completed" ? ["reviewing", "Review Tracker feedback"] as const
    : ["idle", "Lesson and practice"] as const;

  return <div className="classroom-reader grid gap-5" data-text={textOnly}>
    {/* Preload the catalog shell. StudyHome still reads authorized topics on mount. */}
    <Link href="/classroom" prefetch={true} className="w-fit rounded text-sm font-semibold text-primary underline-offset-4 hover:underline">← Reviewed topics</Link>
    <header>
      <h1 className="break-words text-4xl font-bold tracking-tight">{topic?.label ?? lesson?.topic_id.replaceAll("-", " ") ?? "Classroom lesson"}</h1>
      <GuideLine state={presentation[0]} feedback={Boolean(lesson?.score)}>{presentation[1]}</GuideLine>
      {lesson && <div className="mt-3 flex flex-wrap items-center gap-3">
        <span role="status">{accepted ? "Submission accepted" : <StatusChip status={lesson.status} />}</span>
        <button className="quiet" type="button" aria-pressed={textOnly} onClick={toggle}>Text only</button>
      </div>}
    </header>
    {problem && <section className="grid gap-2"><h2 className="text-xl font-bold">Lesson update interrupted</h2>
      <p>Check this same lesson again to recover its saved state.</p><ErrorPanel error={problem.error} retry={refresh} signInHref={"/auth/login?next=" + encodeURIComponent("/classroom/" + id)} /></section>}
    {!lesson && !problem && <LoadingPanel label="Loading lesson…" />}
    {accepted && lesson?.status === "awaiting_answers" && <LoadingPanel label="Submission accepted. Checking assessment status…" />}
    {!problem && lesson && pending(lesson) && <section className="surface grid gap-2 p-6">
      {lesson.status === "scoring" && <AgentLabel role="tracker" />}
      <h2 className="text-lg font-bold">{lesson.status === "scoring" ? "Assessment processing" : lessonLabels[lesson.status]}</h2>
      <p className="text-muted-foreground">{lesson.status === "queued" ? "Your lesson is waiting for an available classroom worker."
        : lesson.status === "scoring" ? "Your answers were received. Check back for the completed lesson."
        : "The classroom worker is preparing your lesson. This page checks for updates automatically."}</p>
      {lesson.score && <p>Accepted score: {lesson.score.correct_count} of {lesson.score.total_count}</p>}
    </section>}
    {!problem && lesson?.status === "failed" && <section className="surface grid justify-items-start gap-3 p-6">
      <h2 className="text-lg font-bold">{lesson.reason === "recovery_required" ? "This lesson needs recovery" : "The lesson could not finish"}</h2>
      <p className="text-muted-foreground">{lesson.reason === "recovery_required" ? "The classroom could not verify the saved lesson. Any accepted score is shown below." : "Check the lesson again or choose another reviewed topic."}</p>
      {lesson.score && <p>Accepted score: {lesson.score.correct_count} of {lesson.score.total_count}</p>}
      {lesson.retry_allowed && <button className="action" type="button" disabled={retrying} onClick={() => void retry()}>{retrying ? "Requesting retry…" : "Retry lesson"}</button>}
    </section>}
    {lesson?.status === "expired" && <section className="surface grid justify-items-start gap-3 p-6">
      <h2 className="text-lg font-bold">Start a new lesson</h2>
      <p className="text-muted-foreground">This lesson or its practice window has expired.</p>
      <Link className="action" href="/classroom">Choose a topic</Link>
    </section>}
    {lesson?.status === "completed" && <AssessmentResults lesson={lesson} />}
    {lesson?.content && (lesson.status === "awaiting_answers" || lesson.status === "completed") && <>
      {!(focus && practice) && !accepted && <>
        <nav className="lesson-index" aria-label="Lesson sections">
          <a href="#explanation">Lesson</a>
          {canDraw && <button ref={boardButton} aria-expanded={board} onClick={() => {
            setBoard(true);
            requestAnimationFrame(() => document.getElementById("lesson-board")?.focus());
          }}>Board</button>}
          {!!lesson.content.doubts.length && <a href="#discussion">Discussion</a>}
          {practice && <a href="#practice">Practice</a>}
          {lesson.score && <a href="#result-heading">Results</a>}
        </nav>
        <div className="lesson-spread">
          <article id="explanation" tabIndex={-1} className="lesson-paper surface">
            <AgentLabel role="teacher" />
            <h2 className="text-2xl font-bold">Explanation</h2>
            {lesson.content.personalized && <p className="text-sm font-semibold text-primary">Personalized from earlier classroom practice</p>}
            <LessonText text={lesson.content.explanation} />
            <VoiceNarration label="Read Teacher explanation" text={lesson.content.explanation} role="teacher" />
          </article>
          <aside className="lesson-rail grid gap-4" aria-label="Learning resources">
            {canDraw && board ? <section id="lesson-board" tabIndex={-1} className="grid gap-4">
              <h2 className="text-xl font-bold">Worked example</h2>
              <LessonBoard topic={topic.id} version={topic.curriculum_version} />
              <button className="control" onClick={() => { setBoard(false); boardButton.current?.focus(); }}>Close board</button>
            </section> : <section className="grid gap-2">
              <h2 className="text-xl font-bold">Study alongside</h2>
              {canDraw && <button className="control" onClick={() => boardButton.current?.click()}>Open worked example</button>}
              <p className="text-sm text-muted-foreground">Ask a separate question without sending your lesson or answers.</p>
              <Link className="quiet justify-self-start" href="/tutor" prefetch={false} target="_blank" rel="noopener noreferrer">Private tutor (new tab)</Link>
            </section>}
          </aside>
          {lesson.content.doubts.length > 0 && <section id="discussion" tabIndex={-1} className="lesson-paper surface">
            <h2 className="text-xl font-bold">Questions from a classmate</h2>
            <GuideLine state="reviewing">{lesson.content.doubts.some(item => item.reply)
              ? "Compare the Classmate’s question with the Teacher’s reply"
              : "Consider the Classmate’s question"}</GuideLine>
            {lesson.content.doubts.map((item, i) => <div key={i} className="grid gap-3">
              <AgentLabel role="classmate" />
              <LessonText text={item.question} />
            <VoiceNarration label="Read Classmate question" text={item.question} role="classmate" />
              {item.reply && <div className="grid gap-2 border-l-2 border-primary pl-4">
                <AgentLabel role="teacher" /><LessonText text={item.reply} />
            <VoiceNarration label="Read Teacher reply" text={item.reply} role="teacher" />
              </div>}
            </div>)}
          </section>}
        </div>
      </>}
      {practice && <Assessment focused={focus} toggleFocus={toggleFocus}
        key={JSON.stringify([lesson.gate_token, lesson.content.questions.map((item) => item.question_id)])}
        lesson={lesson}
        onSnapshot={(snapshot) => {
          setLesson(snapshot);
          if (pending(snapshot)) refresh();
        }}
        onAccept={(ack) => {
          acknowledged.current = true;
          initialDelay.current = ack.poll_after_seconds;
          setAccepted(ack);
          refresh();
        }}
      />}
    </>}
  </div>;
}
