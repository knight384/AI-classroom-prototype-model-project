"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { AgentLabel, LessonText } from "@/components/workspace/content";
import { ErrorPanel, LoadingPanel, StatusChip, lessonLabels } from "@/components/workspace/states";
import { classroomApi, pollClassroom } from "@/lib/classroom-api";
import type { components } from "@/types/api.generated";

type Detail = components["schemas"]["LessonDetail"];
const pending = (lesson: Detail) => ["queued", "generating", "scoring"].includes(lesson.status);

export function LessonReader({ id }: { id: string }) {
  const [lesson, setLesson] = useState<Detail | null>(null);
  const [topic, setTopic] = useState<string>();
  const [problem, setProblem] = useState<{ error: unknown } | null>(null);
  const [round, setRound] = useState(0);
  const [retrying, setRetrying] = useState(false);
  const retryKey = useRef<string | null>(null);
  const retryLock = useRef(false);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    let topicRequested = false;
    void pollClassroom((signal) => classroomApi.lesson(id, signal), pending, signal, (snapshot) => {
      if (signal.aborted) return;
      setLesson(snapshot);
      if (!topicRequested) {
        topicRequested = true;
        void classroomApi.topics(signal).then((items) => {
          if (!signal.aborted) setTopic(items.find((item) => item.id === snapshot.topic_id)?.label);
        }).catch(() => undefined);
      }
    }).catch((error: unknown) => { if (!signal.aborted) setProblem({ error }); });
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

  return <div className="mx-auto grid w-full max-w-3xl gap-5">
    <Link href="/classroom" className="w-fit rounded text-sm font-semibold text-primary underline-offset-4 hover:underline">← Reviewed topics</Link>
    <header>
      <h1 className="break-words text-4xl font-bold tracking-tight">{topic ?? lesson?.topic_id.replaceAll("-", " ") ?? "Classroom lesson"}</h1>
      {lesson && <div role="status" className="mt-3"><StatusChip status={lesson.status} /></div>}
    </header>
    {problem && <ErrorPanel error={problem.error} retry={refresh} />}
    {!lesson && !problem && <LoadingPanel label="Loading lesson…" />}
    {lesson && pending(lesson) && <section className="surface grid gap-2 p-6">
      <h2 className="text-lg font-bold">{lessonLabels[lesson.status]}</h2>
      <p className="text-muted-foreground">{lesson.status === "queued" ? "Your lesson is waiting for an available classroom worker."
        : lesson.status === "scoring" ? "Your answers were received. Check back for the completed lesson."
        : "The classroom worker is preparing your lesson. This page checks for updates automatically."}</p>
      {lesson.score && <p>Accepted score: {lesson.score.correct_count} of {lesson.score.total_count}</p>}
    </section>}
    {lesson?.status === "failed" && <section className="surface grid justify-items-start gap-3 p-6">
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
    {lesson?.status === "completed" && lesson.score && <section className="surface grid gap-2 p-6">
      <AgentLabel role="tracker" /><h2 className="text-xl font-bold">Lesson complete</h2>
      <p>Score: {lesson.score.correct_count} of {lesson.score.total_count}</p>
      {lesson.score.feedback_status === "unavailable" && <p className="text-muted-foreground">Additional feedback is unavailable.</p>}
    </section>}
    {lesson?.content && (lesson.status === "awaiting_answers" || lesson.status === "completed") && <>
      <section className="surface grid gap-4 p-5 sm:p-7">
        <AgentLabel role="teacher" />
        <h2 className="text-2xl font-bold">Explanation</h2>
        {lesson.content.personalized && <p className="text-sm font-semibold text-primary">Personalized from earlier classroom practice</p>}
        <LessonText text={lesson.content.explanation} />
        {lesson.status === "awaiting_answers" && lesson.content.questions.length > 0 && <Link className="control w-fit" href="#practice">Preview practice questions</Link>}
      </section>
      {lesson.content.doubts.length > 0 && <section className="surface grid gap-4 p-5 sm:p-7">
        <AgentLabel role="classmate" />
        <h2 className="text-2xl font-bold">Questions from a classmate</h2>
        {lesson.content.doubts.map((item, i) => <div key={i} className="grid gap-3 rounded-xl border border-border p-4">
          <LessonText text={item.question} />
          {item.reply && <><AgentLabel role="teacher" /><LessonText text={item.reply} /></>}
        </div>)}
      </section>}
      {lesson.status === "awaiting_answers" && <section id="practice" tabIndex={-1} className="surface grid gap-4 p-5 sm:p-7">
        <AgentLabel role="quiz" />
        <h2 className="text-2xl font-bold">Practice preview</h2>
        {lesson.content.includes_targeted_retest && <p className="text-sm text-muted-foreground">Includes a review question from previous practice.</p>}
        <ol className="grid list-decimal gap-4 pl-5">
          {lesson.content.questions.map((item) => <li key={item.question_id}>
            <LessonText text={item.prompt} />
            <ul className="mt-2 grid gap-1">{item.options.map((option) => <li className="break-words" key={option.choice}>{option.choice}. {option.label}</li>)}</ul>
          </li>)}
        </ol>
      </section>}
    </>}
  </div>;
}