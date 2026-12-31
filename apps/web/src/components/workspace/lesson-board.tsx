"use client";

import { VoiceNarration } from "./voice-controls";

import { Component, type ReactNode, useEffect, useRef, useState } from "react";
import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";
import { SceneBlock } from "./scene-block";

type Scene = components["schemas"]["ReviewedVisual"];

class SafeBoard extends Component<{ children: ReactNode }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    return this.state.failed ? <p role="status">Board unavailable. Continue with the written lesson.</p> : this.props.children;
  }
}

export default function LessonBoard({ topic, version }: { topic: string; version: string }) {
  const [scene, setScene] = useState<Scene | null>();
  const [attempt, setAttempt] = useState(0);
  const [count, setCount] = useState(1);
  const last = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]);
    void studyRequest<Scene>("/api/classroom/study/visuals/" + encodeURIComponent(topic), { signal })
      .then(value => {
        if (controller.signal.aborted) return;
        if (value.topic_id !== topic || value.curriculum_version !== version ||
            !Array.isArray(value.steps) || !value.steps.length || value.steps.length > 8 ||
            !value.steps.every(step => step.title && step.description && step.blocks.length)) {
          setScene(null);
        } else setScene(value);
      }).catch(() => { if (!controller.signal.aborted) setScene(null); });
    return () => controller.abort();
  }, [topic, version, attempt]);

  useEffect(() => { if (count > 1) last.current?.focus(); }, [count]);

  if (scene === undefined) return <p role="status">Loading reviewed example…</p>;
  if (!scene) return <div className="grid gap-3">
    <p role="status">The board is unavailable. You can still read the lesson and practise.</p>
    <button className="control" onClick={() => { setScene(undefined); setAttempt(n => n + 1); }}>Retry board</button>
  </div>;
  return <SafeBoard>
    <p role="status">Showing {count} of {scene.steps.length} steps</p>
    {scene.steps.slice(0, count).map((step, i) => <section className="grid gap-3 border-t border-border pt-4" key={i}>
      <h3 className="font-bold" tabIndex={-1} ref={i === count - 1 ? last : undefined}>{i + 1}. {step.title}</h3>
      <p>{step.description}</p>
            <VoiceNarration label="Read worked example" text={step.title + ". " + step.description} role="teacher" />
      {step.blocks.map((block, index) => <SceneBlock key={index} block={block} />)}
    </section>)}
    {count < scene.steps.length && <div className="flex flex-wrap gap-2">
      <button className="control" onClick={() => setCount(count + 1)}>Next step</button>
      <button className="quiet" onClick={() => setCount(scene.steps.length)}>Show all</button>
    </div>}
  </SafeBoard>;
}
