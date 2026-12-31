"use client";

import { CurrentPortrait } from "./guide-picker";

import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";

import { AgentPortrait, type AgentRole } from "@/components/workspace/content";
import { browserVoice, transcriptLimit, type VoiceEvent, type VoiceProvider } from "@/lib/voice";



const noVoiceOnServer = () => false;
const noCapabilityChanges = () => () => {};

function subscribeVoices(update: () => void) {
  const engine = window.speechSynthesis;
  engine?.addEventListener("voiceschanged", update);
  return () => engine?.removeEventListener("voiceschanged", update);
}

function useVoiceSession() {
  const current = useRef<ReturnType<VoiceProvider["narrate"]>>(null);
  const [status, setStatus] = useState<VoiceEvent>("finished");
  const mounted = useRef(false);
  const cancel = useCallback(() => current.current?.cancel(), []);
  useEffect(() => {
    mounted.current = true;
    window.addEventListener("pagehide", cancel);
    return () => {
      mounted.current = false;
      window.removeEventListener("pagehide", cancel);
      cancel();
    };
  }, [cancel]);
  return {
    cancel,
    finish: () => current.current?.finish(),
    connect: (open: (observe: (event: VoiceEvent) => void) => NonNullable<typeof current.current>) => {
      try { current.current = open((event) => { if (mounted.current) setStatus(event); }); }
      catch { if (mounted.current) setStatus("unavailable"); }
    },
    status,
    busy: status === "starting" || status === "active",
  };
}

export function VoiceDictation({ disabled, onConfirm }: { disabled: boolean; onConfirm: (text: string) => void }) {
  const voice = useVoiceSession();
  const supported = useSyncExternalStore(noCapabilityChanges, browserVoice.canTranscribe, noVoiceOnServer);
  const [draft, setDraft] = useState("");
  const cancel = voice.cancel;
  useEffect(() => { if (disabled) cancel(); }, [cancel, disabled]);

  return <section className="grid gap-2" aria-label="Voice dictation">
    {voice.status === "active" && <CurrentPortrait expression="listening" />}
    <p className="text-sm text-muted-foreground">
      {supported ? "Dictation uses on-device recognition if your browser has a language pack. Review the transcript before using it."
        : "On-device dictation is unavailable. You can type your question."}
    </p>
    {supported && <section className="flex flex-wrap gap-2">
      <button type="button" className="control" disabled={disabled || voice.busy || Boolean(draft)}
        onClick={() => {
          voice.connect((observe) => browserVoice.transcribe(observe, setDraft));
        }}>Start microphone</button>
      {voice.busy && <>
        <button type="button" className="control" onClick={() => voice.finish()}>Stop recording</button>
        <button type="button" className="control" onClick={() => {
          voice.cancel(); setDraft("");
        }}>Cancel recording</button>
      </>}
    </section>}
    {voice.busy && <p role="status">{voice.status === "active" ? "Microphone listening." : "Starting microphone…"}</p>}
    {voice.status === "permission-denied" && <p role="status">Microphone permission was denied. Check this site’s permissions or type your question.</p>}
    {voice.status === "language-unavailable" && <p role="status">The on-device language pack is unavailable. Check your browser language settings or type your question.</p>}
    {voice.status === "no-speech" && <p role="status">No speech was recognized. Try again or type your question.</p>}
    {voice.status === "unavailable" && <p role="status">Dictation failed. Check your microphone or type your question.</p>}
    {draft && !voice.busy && <section className="grid gap-2">
      <label htmlFor="voice-transcript">Review transcript</label>
      <textarea id="voice-transcript" className="field w-full" value={draft} maxLength={transcriptLimit}
        onChange={(event) => setDraft(event.target.value.slice(0, transcriptLimit))} />
      <section className="flex flex-wrap gap-2">
        <button type="button" className="control" disabled={disabled || !draft.trim()}
          onClick={() => { onConfirm(draft.trim()); setDraft(""); }}>Use transcript as question</button>
        <button type="button" className="control" onClick={() => setDraft("")}>Discard transcript</button>
      </section>
    </section>}
  </section>;
}

export function VoiceNarration({ text, label, role }: { text: string; label: string; role?: AgentRole }) {
  const voice = useVoiceSession();
  const supported = useSyncExternalStore(subscribeVoices, browserVoice.canNarrate, noVoiceOnServer);
  return <section className="flex flex-wrap items-center gap-2" aria-label={label}>
    {!supported && !voice.busy && <p className="text-sm text-muted-foreground">No compatible on-device voice is available. The text is still available.</p>}
    {(voice.busy || (supported && text.trim() && text.length <= 6000)) && <button type="button" className="control"
      onClick={() => {
        if (voice.busy) { voice.cancel(); return; }
        voice.connect((observe) => browserVoice.narrate(text, observe));
      }}>{voice.busy ? "Stop narration" : label}</button>}
    {role && voice.busy && <AgentPortrait role={role} speaking={voice.status === "active"} />}
    {voice.busy && <p role="status">{voice.status === "active" ? "Speaking." : "Preparing narration…"}</p>}
    {voice.status === "unavailable" && <p role="status">Local narration could not play. The text is still available.</p>}
  </section>;
}
