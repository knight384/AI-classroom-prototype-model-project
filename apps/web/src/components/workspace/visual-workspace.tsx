"use client";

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
type Block = Scene["steps"][number]["blocks"][number];

const topics = [
  ["electric-circuits", "Electric circuits"],
  ["ohms-law", "Ohm's law"],
  ["electric-power", "Electric power"],
] as const;

type Point = readonly [number, number];

function project(points: readonly Point[]) {
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const minX = Math.min(...xs), minY = Math.min(...ys);
  const width = Math.max(...xs) - minX;
  const height = Math.max(...ys) - minY;
  const scale = 78 / Math.max(width, height, 1);
  return ([x, y]: Point): Point => [
    50 + (x - minX - width / 2) * scale,
    50 - (y - minY - height / 2) * scale,
  ];
}

function GraphReplay({ points }: { points: readonly number[][] }) {
  const line = useRef<SVGPolylineElement>(null);

  useEffect(() => {
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    function cancelIfReduced() {
      if (preference.matches) line.current?.getAnimations().forEach((animation) => animation.cancel());
    }
    preference.addEventListener("change", cancelIfReduced);
    return () => preference.removeEventListener("change", cancelIfReduced);
  }, []);

  return <>
    <svg className="w-full max-w-md text-primary" viewBox="0 0 100 100" aria-hidden="true">
      <path d="M 12 8 V 88 H 92" fill="none" stroke="currentColor" strokeWidth=".5" />
      <polyline ref={line} points={points.map((point) => point.join(",")).join(" ")}
        pathLength="1" fill="none" stroke="currentColor" strokeWidth="1.5" />
      {points.map(([x, y]) => <circle key={x} cx={x} cy={y} r="1.5" fill="currentColor" />)}
    </svg>
    <section className="justify-self-start motion-reduce:hidden">
      <button className="control" onClick={() => {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches || !line.current) return;
      for (const animation of line.current.getAnimations()) animation.cancel();
      line.current.animate([
        { strokeDasharray: "1 1", strokeDashoffset: "1" },
        { strokeDasharray: "1 1", strokeDashoffset: "0" },
      ], { duration: 900, easing: "linear" });
      }}>Trace graph</button>
    </section>
  </>;
}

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
      Up to 500 characters. Annotations stay on this board until you switch visuals or leave the page.
    </p>
  </section>;
}

function SceneBlock({ block }: { block: Block }) {
  switch (block.kind) {
    case "text": return <p>{block.text}</p>;
    case "equation": return <section className="grid gap-2">
      <p className="text-2xl font-semibold">{block.expression}</p>
      <p>{block.explanation}</p>
    </section>;
    case "graph": {
      const xs = block.points.map(([x]) => x);
      const ys = block.points.map(([, y]) => y);
      const minX = Math.min(...xs);
      const minY = Math.min(...ys);
      const width = Math.max(...xs) - minX;
      const height = Math.max(...ys) - minY || 1;
      const points = block.points.map(([x, y]) => {
        const position = 12 + 76 * (x - minX) / width;
        return [position, 88 - 76 * (y - minY) / height];
      });
      return <figure className="grid gap-3">
        <figcaption>{block.vertical} versus {block.horizontal}</figcaption>
        <GraphReplay points={points} />
        <table className="w-full max-w-md text-left">
          <thead><tr><th scope="col">{block.horizontal}</th><th scope="col">{block.vertical}</th></tr></thead>
          <tbody>{block.points.map(([x, y]) => <tr key={x}><td>{x}</td><td>{y}</td></tr>)}</tbody>
        </table>
      </figure>;
    }
    case "flowchart": return <ol className="grid gap-2 list-decimal pl-5">
      {block.steps.map((item, index) => <li key={index}>{item}</li>)}
    </ol>;
    case "timeline": return <ol className="grid gap-2">
      {block.entries.map((item, index) => <li key={index}><strong>{item.when}</strong> {item.event}</li>)}
    </ol>;
    case "circuit": {
      const total = block.components.length;
      const symbols = {
        battery: "M 0 -6 V 6 M 4 -4 V 4",
        resistor: "M -6 0 L -4 -3 L -2 3 L 0 -3 L 2 3 L 4 -3 L 6 0",
        lamp: "M -4 0 A 4 4 0 1 1 4 0 A 4 4 0 1 1 -4 0 M -3 -3 L 3 3 M -3 3 L 3 -3",
        "switch-open": "M -5 0 L 4 -4",
        "switch-closed": "M -5 0 H 5",
      };
      const width = total * 24 + 12;
      return <figure className="grid gap-3">
        <figcaption>Circuit components in connection order</figcaption>
        <svg className="w-full max-w-md text-primary" viewBox={`0 0 ${width} 40`} aria-hidden="true">
          <path d={`M 12 12 H 8 V 32 H ${width - 8} V 12 H ${width - 12}`}
            fill="none" stroke="currentColor" />
          {block.components.map((item, index) => <g key={index} transform={`translate(${18 + 24 * index} 12)`}>
            <path d={symbols[item.symbol]} fill="none" stroke="currentColor" strokeWidth="1.3" />
            {index < total - 1 && <path d="M 6 0 H 18" stroke="currentColor" />}
          </g>)}
        </svg>
        <ol aria-label="Circuit components" className="flex list-decimal flex-wrap gap-x-8 gap-y-2 pl-5">
          {block.components.map((item, index) => <li key={index}>{item.label}</li>)}
        </ol>
      </figure>;
    }
    case "physics": {
      const position = project(block.vectors.flatMap((item) => [item.start, item.end]));
      return <figure className="grid gap-3">
        <figcaption>Physics vectors</figcaption>
        <svg className="w-full max-w-md text-primary" viewBox="0 0 100 100" aria-hidden="true">
          {block.vectors.map((item, index) => {
            const [x, y] = position(item.start), [endX, endY] = position(item.end);
            const angle = Math.atan2(endY - y, endX - x);
            return <g key={index}>
              <path d={`M ${x} ${y} L ${endX} ${endY}`} fill="none" stroke="currentColor" />
              <path d={`M -5 -2 L 0 0 L -5 2`} fill="none" stroke="currentColor"
                transform={`translate(${endX} ${endY}) rotate(${angle * 180 / Math.PI})`} />
              <text x={(x + endX) / 2} y={(y + endY) / 2 - 3} fill="currentColor" fontSize="5">{index + 1}</text>
            </g>;
          })}
        </svg>
        <ol className="grid list-decimal gap-2 pl-5">
          {block.vectors.map((item, index) => <li key={index}>{item.label} from ({item.start.join(", ")}) to ({item.end.join(", ")})</li>)}
        </ol>
      </figure>;
    }
    case "geometry": {
      const position = project(block.vertices);
      return <figure className="grid gap-3">
        <figcaption>Geometry diagram</figcaption>
        <svg className="w-full max-w-md text-primary" viewBox="0 0 100 100" aria-hidden="true">
          <polygon points={block.vertices.map((point) => position(point).join(",")).join(" ")}
            fill="none" stroke="currentColor" />
          {block.vertices.map((point, index) => {
            const [x, y] = position(point);
            return <text key={index} x={x + 2} y={y - 2} fill="currentColor" fontSize="5">{index + 1}</text>;
          })}
        </svg>
        <ol aria-label="Geometry vertices" className="grid list-decimal gap-2 pl-5">
          {block.vertices.map((point, index) => <li key={index}>({point.join(", ")})</li>)}
        </ol>
      </figure>;
    }
  }
}

export function VisualWorkspace() {
  const [topic, setTopic] = useState<string>("ohms-law");
  const [result, setResult] = useState<{ topic: string; scene?: Scene; error?: string }>();
  const [step, setStep] = useState(0);
  const [zoom, setZoom] = useState(100);
  const viewport = useRef<HTMLElement>(null);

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
    <header><h1 className="text-4xl font-bold tracking-tight">Visual learning</h1></header>
    <section className="surface grid gap-4 p-5 sm:p-7" aria-label="Visual topic">
      <label htmlFor="visual-topic">Reviewed topic</label>
      <select id="visual-topic" className="field max-w-sm" value={topic} onChange={(event) => {
        setTopic(event.target.value);
        setOpened(undefined);
        setStep(0);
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
            setOpened(row);
            setStep(0);
          })}>{item.title}</button>
          <button className="control" disabled={busy} aria-label={"Delete saved " + item.title}
            onClick={() => {
              if (!window.confirm("Delete this saved visual?")) return;
              void changeLibrary(async () => {
                await studyRequest<void>(savedPath + "/" + item.id, { method: "DELETE" });
                setSaved((items) => items.filter((entry) => entry.id !== item.id));
                if (opened?.id === item.id) {
                  setOpened(undefined);
                  setStep(0);
                }
                setNotice("Saved visual deleted.");
              });
            }}>Delete</button>
        </li>)}
      </ul>}
      {current?.scene && !opened && <button className="control justify-self-start"
        disabled={busy} onClick={save}>Save visual</button>}
      {opened && <button className="control justify-self-start" disabled={busy}
        onClick={() => { setOpened(undefined); setStep(0); }}>Back to reviewed topic</button>}
    </section>
    <VisualGeneration onResult={(row) => {
      setSaved((items) => [row, ...items.filter((item) => item.id !== row.id)]);
      setOpened(row);
      setStep(0);
    }} />
    {opened?.source && <section className="surface grid gap-3 p-5">
      <h2 className="font-semibold">AI-generated visual</h2>
      {opened.source.kind === "lesson" && <Link className="underline" href={`/classroom/${opened.source.lesson}`}>Open source lesson</Link>}
      {opened.citations?.map((citation) => <Link key={citation.id} className="underline"
        href={`/study?document=${citation.document_id}&page=${citation.page}`}>
        {citation.document_name}, page or slide {citation.page}
      </Link>)}
    </section>}
    {!current && <LoadingPanel label="Loading the visual explanation." />}
    {current?.error && <section className="surface grid gap-3 p-5">
      <p role="alert">{current.error}</p>
      <button className="control justify-self-start" onClick={() => { setResult(undefined); retry(attempt + 1); }}>Retry visual</button>
    </section>}
    {scene && active && <section className="surface grid gap-4 p-5 sm:p-7" aria-labelledby="visual-step-title">
      <h2 id="visual-step-title" className="text-2xl font-bold">{active.title}</h2>
      <p>{active.description}</p>
      <VoiceNarration key={(opened?.id ?? topic) + ":" + step} text={active.title + ". " + active.description} label="Read whiteboard step" role="teacher" />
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
      <section ref={viewport} tabIndex={0} aria-label="Visual whiteboard"
        className="min-w-0 max-w-full overflow-auto rounded-lg border border-border focus-visible:outline focus-visible:outline-primary">
        <section className="grid gap-4 p-4" style={{ width: zoom + "%" }}>
          {active.blocks.map((block, index) => <SceneBlock key={index} block={block} />)}
        </section>
      </section>
      <StepAnnotations key={opened?.id ?? topic} step={step} />
      <nav className="flex flex-wrap items-center gap-3" aria-label="Visual explanation steps">
        <button className="control" disabled={step === 0} onClick={() => setStep(step - 1)}>Previous step</button>
        <p role="status">Step {step + 1} of {scene.steps.length}</p>
        <button className="control" disabled={step === scene.steps.length - 1} onClick={() => setStep(step + 1)}>Next step</button>
      </nav>
    </section>}
  </>;
}
