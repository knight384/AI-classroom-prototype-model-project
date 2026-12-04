"use client";

import { useEffect, useRef, useState } from "react";

import { LessonText } from "@/components/workspace/content";
import { ErrorPanel, LoadingPanel } from "@/components/workspace/states";
import { ClassroomApiError, classroomApi, pollClassroom } from "@/lib/classroom-api";
import { useClassroomPages } from "@/lib/use-classroom-pages";
import type { components } from "@/types/api.generated";

type Cleanup = components["schemas"]["CleanupView"];
type Operation = Cleanup["status"] | "sending" | "uncertain";
const displayDate = new Intl.DateTimeFormat("en", { dateStyle: "medium", timeZone: "UTC" });

export function LearningMemory() {
  const memory = useClassroomPages(classroomApi.memory);
  const [status, setStatus] = useState<Operation | null>(null);
  const [problem, setProblem] = useState<{ error: unknown } | null>(null);
  const [checking, setChecking] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const button = useRef<HTMLButtonElement>(null);
  const activity = useRef<HTMLElement>(null);
  const active = useRef<AbortController | null>(null);
  const intent = useRef<{ key: string; operationId?: string } | null>(null);

  useEffect(() => () => active.current?.abort(), []);

  async function clear() {
    if (active.current) return;
    intent.current ??= { key: crypto.randomUUID() };
    const command = intent.current;
    const controller = new AbortController();
    const { signal } = controller;
    active.current = controller;
    setChecking(true);
    setProblem(null);
    dialog.current?.close();

    let accepted = Boolean(command.operationId);
    try {
      let delay: number | undefined;
      if (!command.operationId) {
        setStatus("sending");
        memory.reset(false);
        const ack = await classroomApi.clearMemory(command.key, signal);
        signal.throwIfAborted();
        command.operationId = ack.operation_id;
        delay = ack.poll_after_seconds;
        accepted = true;
      }
      const id = command.operationId;
      setStatus("pending");
      await pollClassroom(
        (signal) => classroomApi.cleanupStatus(id, signal),
        (result) => result.status === "pending",
        signal,
        (result) => {
          setStatus(result.status);
          if (result.status === "complete") {
            intent.current = null;
            memory.reset(true);
          }
        },
        undefined,
        delay,
      );
    } catch (error) {
      if (signal.aborted) return;
      if (!accepted && error instanceof ClassroomApiError && [400, 401, 403, 404, 409, 422, 429].includes(error.status)) {
        setStatus(null);
        if (error.status !== 401 && error.status !== 403) memory.reset(true);
      } else {
        setStatus(accepted ? "pending" : "uncertain");
      }
      setProblem({ error });
    } finally {
      if (active.current === controller) {
        active.current = null;
        setChecking(false);
      }
    }
  }

  function focusAfterDialog() {
    (active.current ? activity.current : button.current)?.focus();
  }

  const accessDenied = problem?.error instanceof ClassroomApiError && [401, 403].includes(problem.error.status);
  const showMemory = !accessDenied && (status === null || status === "complete");
  return <>
    <header>
      <h1 className="text-4xl font-bold tracking-tight">Learning memory</h1>
      <p className="mt-2 text-muted-foreground">Review tentative observations the classroom can use to personalize future practice.</p>
    </header>
    <section ref={activity} tabIndex={-1} className="surface grid justify-items-start gap-3 p-5 sm:p-7" aria-labelledby="memory-controls">
      <h2 id="memory-controls" className="text-xl font-bold">Memory controls</h2>
      <p>Clearing memory removes saved observations used for personalization and starts checkpoint cleanup. Lesson history and accepted scores are retained.</p>
      <div role="status" className="text-sm">
        {status === "sending" && "Requesting memory clear…"}
        {status === "uncertain" && "The request was not confirmed. Retry the same request to recover its receipt."}
        {status === "pending" && "Memory clearing was accepted. Checkpoint cleanup is pending."}
        {status === "complete" && "Memory clearing and checkpoint cleanup are complete."}
        {status === "needs_retry" && "Observations were cleared. Checkpoint cleanup needs operator attention."}
      </div>
      {problem && <ErrorPanel error={problem.error} retry={() => void clear()} />}
      {status === "needs_retry" && <button className="control" type="button" disabled={checking} onClick={() => void clear()}>Check cleanup status</button>}
      {showMemory && !problem && <button ref={button} type="button" className="control" onClick={() => dialog.current?.showModal()}>Clear learning memory</button>}
    </section>
    {showMemory && <section className="grid gap-3" aria-labelledby="observations">
      <h2 id="observations" className="text-xl font-bold">Saved observations</h2>
      {memory.items.length > 0 && <ul className="surface divide-y divide-border">
        {memory.items.map((item) => <li className="grid gap-2 p-5" key={JSON.stringify(item)}>
          <h3 className="font-semibold">{item.concept_id.replaceAll("-", " ")}</h3>
          <p className="text-sm font-medium">{item.status === "resolved" ? "Resolved by later practice" : "Possible misconception"}</p>
          <LessonText text={item.tentative_note} />
          <p className="text-sm text-muted-foreground">Observed <time dateTime={item.observed_at}>{displayDate.format(new Date(item.observed_at))}</time>
            {item.resolved_at && <> · Resolved <time dateTime={item.resolved_at}>{displayDate.format(new Date(item.resolved_at))}</time></>}
          </p>
        </li>)}
      </ul>}
      {memory.loading && <LoadingPanel label="Loading observations…" />}
      {memory.problem && <ErrorPanel error={memory.problem.error} retry={() => void memory.load(memory.problem?.more ? memory.cursor : null)} />}
      {!memory.loading && !memory.problem && !memory.items.length && <p className="surface p-5">No saved observations.</p>}
      {memory.cursor && !memory.problem && <button className="control justify-self-start" type="button" disabled={memory.loading} onClick={() => void memory.load(memory.cursor)}>Load more observations</button>}
    </section>}
    <dialog ref={dialog} className="assessment-dialog surface m-auto w-[calc(100%-2rem)] max-w-md p-6 text-foreground" aria-labelledby="clear-title" onClose={focusAfterDialog}>
      <h2 id="clear-title" className="text-xl font-bold">Clear learning memory?</h2>
      <p className="my-4 text-muted-foreground">This permanently removes saved observations. You can keep your lesson history and scores.</p>
      <div className="flex flex-wrap gap-2">
        <button className="control" type="button" onClick={() => dialog.current?.close()}>Keep memory</button>
        <button className="action" type="button" onClick={() => void clear()}>Clear memory</button>
      </div>
    </dialog>
  </>;
}