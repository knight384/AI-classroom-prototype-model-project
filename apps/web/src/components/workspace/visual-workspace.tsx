"use client";

import { CurrentPortrait } from "./guide-picker";

import { SceneBlock } from "./scene-block";
import Link from "next/link";
import { VoiceNarration } from "@/components/workspace/voice-controls";
import { useEffect, useRef, useState } from "react";

import { LoadingPanel } from "@/components/workspace/states";
import { VisualGeneration } from "@/components/workspace/visual-generation";
import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Scene = components["schemas"]["ReviewedVisual"];
type SavedVisual = components["schemas"]["SavedVisualView"];
type SavedSummary = components["schemas"]["SavedVisualSummary"];
const savedPath = "/api/classroom/study/saved-visuals";
const topics = [
  ["electric-circuits", "Electric circuits"],
  ["ohms-law", "Ohm's law"],
  ["electric-power", "Electric power"],
] as const;

function StepAnnotations({ step }: { step: number }) {
  const [annotations, setAnnotations] = useState<Record<number, string>>({});
  return <section className="grid gap-2">
    <label htmlFor="whiteboard-annotation" className="font-semibold">Your step annotation</label>
    <textarea id="whiteboard-annotation" className="field min-h-24 max-w-full" maxLength={500}
      aria-describedby="whiteboard-annotation-help" value={annotations[step] ?? ""}
      onChange={(event) => {
        const text = event.target.value.slice(0, 500);
        setAnnotations((previous) => ({ ...previous, [step]: text }));
      }} />
    <p id="whiteboard-annotation-help" className="text-sm text-muted-foreground">
      Temporary only · Up to 500 characters. Annotations stay on this board until you switch visuals or leave the page.
    </p>
  </section>;
}

export function VisualWorkspace() {
  const [manage, setManage] = useState(false);
  useEffect(() => {
    if (!new URLSearchParams(location.search).has("document")) return;
    const frame = requestAnimationFrame(() => setManage(true));
    return () => cancelAnimationFrame(frame);
  }, []);
  const [topic, setTopic] = useState<string>("ohms-law");
  const [result, setResult] = useState<{ topic: string; scene?: Scene; error?: string }>();
  const [step, setStep] = useState(0);
  const [zoom, setZoom] = useState(100);
  const viewport = useRef<HTMLElement>(null);
  const stepHeading = useRef<HTMLHeadingElement>(null);
  const navigating = useRef(false);
  function changeStep(next: number) {
    navigating.current = true;
    setStep(next);
  }
  useEffect(() => {
    if (navigating.current) stepHeading.current?.focus();
    navigating.current = false;
  }, [step]);

  function openBoard(row: SavedVisual) {
    setOpened(row);
    resetView();
    setStep(0);
    setManage(false);
    requestAnimationFrame(() => viewport.current?.focus());
  }

  function resetView() {
    setZoom(100);
    viewport.current?.scrollTo({ left: 0, top: 0 });
  }
  const [attempt, retry] = useState(0);
  const [saved, setSaved] = useState<SavedSummary[]>([]);
  const [opened, setOpened] = useState<SavedVisual>();
  const [busy, setBusy] = useState(false);
  const [libraryError, setLibraryError] = useState("");
  const [notice, setNotice] = useState("");
  const command = useRef<{ topic: string; key: string } | undefined>(undefined);

  useEffect(() => {
    const controller = new AbortController();
    void studyRequest<SavedSummary[]>(savedPath, { signal: controller.signal }).then(
      (rows) => { if (!controller.signal.aborted) setSaved(rows); },
      () => { if (!controller.signal.aborted) setLibraryError("Could not load saved visuals."); },
    );
    return () => controller.abort();
  }, []);

  async function changeLibrary(action: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setLibraryError("");
    setNotice("");
    try {
      await action();
    } catch (error) {
      setLibraryError(error instanceof Error ? error.message : "Could not update saved visuals.");
    } finally {
      setBusy(false);
    }
  }

  function save() {
    if (command.current?.topic !== topic) command.current = { topic, key: crypto.randomUUID() };
    const key = command.current.key;
    void changeLibrary(async () => {
      const row = await studyRequest<SavedVisual>(savedPath, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Idempotency-Key": key },
        body: JSON.stringify({ topic_id: topic }),
      });
      setSaved((items) => [row, ...items.filter((item) => item.id !== row.id)]);
      setNotice("Visual saved.");
      command.current = undefined;
    });
  }

  useEffect(() => {
    const controller = new AbortController();
    void studyRequest<Scene>("/api/classroom/study/visuals/" + encodeURIComponent(topic), {
      signal: controller.signal,
    }).then((scene) => {
      if (!controller.signal.aborted) setResult({ topic, scene });
    }, (error: unknown) => {
      if (!controller.signal.aborted) setResult({
        topic, error: error instanceof Error ? error.message : "Could not load the visual explanation.",
      });
    });
    return () => controller.abort();
  }, [topic, attempt]);

  const current = result?.topic === topic ? result : undefined;
  const scene = opened?.scene ?? current?.scene;
  const active = scene?.steps[step];
  return <>
    <header><h1 className="text-4xl font-bold tracking-tight">Visual learning</h1><CurrentPortrait expression={active ? "explaining" : current?.error ? "unavailable" : "neutral"} /></header>
    <nav className="flex flex-wrap gap-2" aria-label="Visual shortcuts">
      {active && <a className="control" href="#diagram">Jump to diagram</a>}
      <button className="control" aria-controls="visual-options" aria-expanded={manage}
        onClick={() => setManage(!manage)}>Topics, saved visuals and generation</button>
    </nav>
    <div id="visual-options" className="study-options" hidden={!manage}>
    <section className="surface grid gap-4 p-5 sm:p-7" aria-label="Visual topic">
      <label htmlFor="visual-topic">Reviewed topic</label>
      <select id="visual-topic" className="field w-full min-w-0 max-w-sm" value={topic} onChange={(event) => {
        setTopic(event.target.value);
        setOpened(undefined);
        resetView(); setStep(0);
      }}>
        {topics.map(([id, name]) => <option key={id} value={id}>{name}</option>)}
      </select>
    </section>
    <section className="surface grid gap-3 p-5 sm:p-7" aria-labelledby="saved-visuals-title">
      <h2 id="saved-visuals-title" className="text-xl font-semibold">Saved visuals</h2>
      {libraryError && <p role="alert">{libraryError}</p>}
      {notice && <p role="status">{notice}</p>}
      {!saved.length && <p>No saved visuals yet.</p>}
      {saved.length > 0 && <ul className="grid gap-2">
        {saved.map((item) => <li key={item.id} className="flex flex-wrap gap-2">
          <button className="control" disabled={busy} onClick={() => void changeLibrary(async () => {
            const row = await studyRequest<SavedVisual>(savedPath + "/" + item.id);
            openBoard(row);
          })}>{item.title}</button>
          <button className="control" disabled={busy} aria-label={"Delete saved " + item.title}
            onClick={() => {
              if (!window.confirm("Delete this saved visual?")) return;
              void changeLibrary(async () => {
                await studyRequest<void>(savedPath + "/" + item.id, { method: "DELETE" });
                setSaved((items) => items.filter((entry) => entry.id !== item.id));
                if (opened?.id === item.id) {
                  setOpened(undefined);
                  resetView(); setStep(0);
                }
                setNotice("Saved visual deleted.");
              });
            }}>Delete</button>
        </li>)}
      </ul>}
      {current?.scene && !opened && <button className="control justify-self-start"
        disabled={busy} onClick={save}>Save visual</button>}
      {opened && <button className="control justify-self-start" disabled={busy}
        onClick={() => { setOpened(undefined); resetView(); setStep(0); }}>Back to reviewed topic</button>}
    </section>
    <VisualGeneration onResult={(row) => {
      setSaved((items) => [row, ...items.filter((item) => item.id !== row.id)]);
      openBoard(row);
    }} />
    </div>
    {!opened && !current && <LoadingPanel label="Loading the visual explanation." />}
    {!opened && current?.error && <section className="surface grid gap-3 p-5">
      <p role="alert">{current.error}</p>
      <button className="control justify-self-start" onClick={() => { setResult(undefined); retry(attempt + 1); }}>Retry visual</button>
    </section>}
    {scene && active && <section className="surface grid gap-4 p-5 sm:p-7" aria-labelledby="visual-step-title">
      <p className="study-kicker">{opened?.title ?? topics.find(([id]) => id === topic)?.[1]}</p>
      <h2 ref={stepHeading} tabIndex={-1} id="visual-step-title" className="text-2xl font-bold">{active.title}</h2>
      <p id="visual-description">{active.description}</p>
      <section id="diagram" ref={viewport} tabIndex={0} aria-label="Visual whiteboard" aria-describedby="visual-description"
        className="min-w-0 max-w-full overflow-auto overscroll-contain scroll-mt-24 rounded-lg border border-border focus-visible:outline focus-visible:outline-primary">
        <section className="grid gap-4 p-4" style={{ width: zoom + "%", "--board-scale": zoom / 100 } as React.CSSProperties }>
          {active.blocks.map((block, index) => <SceneBlock key={index} block={block} />)}
        </section>
      </section>
      <VoiceNarration sourced={Boolean(opened)} key={(opened?.id ?? topic) + ":" + step} text={active.title + ". " + active.description} label="Read whiteboard step" role="teacher" />
      <nav className="flex flex-wrap items-center gap-2" aria-label="Whiteboard view">
        <button className="control" disabled={zoom === 100} onClick={() => setZoom(zoom - 25)}>Zoom out</button>
        <output aria-label="Whiteboard zoom">{zoom}%</output>
        <button className="control" disabled={zoom === 200} onClick={() => setZoom(zoom + 25)}>Zoom in</button>
        <button className="control" disabled={zoom === 100}
          onClick={() => viewport.current?.scrollBy({ left: -160 })}>Pan left</button>
        <button className="control" disabled={zoom === 100}
          onClick={() => viewport.current?.scrollBy({ left: 160 })}>Pan right</button>
        <button className="control" onClick={resetView}>Reset view</button>
      </nav>
      <nav className="flex flex-wrap items-center gap-3" aria-label="Visual explanation steps">
        <button className="control" disabled={step === 0} onClick={() => changeStep(step - 1)}>Previous step</button>
        <p role="status">Step {step + 1} of {scene.steps.length}</p>
        <button className="control" disabled={step === scene.steps.length - 1} onClick={() => changeStep(step + 1)}>Next step</button>
      </nav>
      <StepAnnotations key={opened?.id ?? topic} step={step} />
    </section>}
    {opened?.source && <section className="surface grid gap-3 p-5">
      <h2 className="font-semibold">AI-generated visual</h2>
      {opened.source.kind === "lesson" && <Link className="underline" href={`/classroom/${opened.source.lesson}`}>Open source lesson</Link>}
      {opened.citations?.map((citation) => <Link key={citation.id} className="underline"
        href={`/study?document=${citation.document_id}&page=${citation.page}`}>
        {citation.document_name}, page or slide {citation.page}
      </Link>)}
    </section>}
  </>;
}
