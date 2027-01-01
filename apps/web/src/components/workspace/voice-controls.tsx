"use client";

import type { Settings as Preferences } from "./preferences";
import { CurrentPortrait, useGuide } from "./guide-picker";

import { createContext, useContext, useLayoutEffect, type ReactNode, useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";

import { AgentPortrait, type AgentRole } from "@/components/workspace/content";
import { onWithdrawal } from "@/lib/withdrawal";
import { browserVoice, localVoices, voiceId, profileFor, stopVoice, transcriptLimit, type VoiceEvent, type VoiceProvider } from "@/lib/voice";



const noVoiceOnServer = () => false;
const noCapabilityChanges = () => () => {};

type Settings = {voice:string; speed: Preferences["speed"]; volume:number; enabled:boolean};
const defaults: Settings = { voice:"", speed:1, volume:1, enabled:true };
type Choice = { id:string; device:SpeechSynthesisVoice };

async function choice(device: SpeechSynthesisVoice): Promise<Choice> {
  const bytes = new TextEncoder().encode(voiceId(device));
  const digest = await crypto.subtle.digest("SHA-256",bytes);
  return {device,id:Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,"0")).join("")};
}
const Speech = createContext({
  settings: defaults, update: (() => {}) as (change: Partial<Settings>) => void,
  voices: [] as Choice[], ended: false, withdrawn: false,
});

export function SpeechProvider({children, path, preferences, change, sessionEnded}: {
  children: ReactNode; path: string; sessionEnded:boolean; preferences: Preferences; change: (patch:Partial<Preferences>)=>void;
}) {
  const settings: Settings = {voice:preferences.voice ?? "",speed:preferences.speed,
    volume:preferences.volume/10,enabled:preferences.narration};
  const [voices, setVoices] = useState<Choice[]>([]);
  const [ended, end] = useState(false);
  const [withdrawn, block] = useState(false);
  useLayoutEffect(() => {
    const unsubscribe = onWithdrawal(id => {
      stopVoice();
      if (id === "session-ended") {
        end(true);
      } else block(true);
    });
    return () => { stopVoice(); unsubscribe(); };
  }, [path]);
  useEffect(() => {
    const synth = window.speechSynthesis;
    let generation = 0;
    const refresh = () => {
      const token = ++generation;
      const devices = window.SpeechSynthesisUtterance ? localVoices() : [];
      void Promise.all(devices.map(choice)).then(result => {
        if (token === generation) setVoices(result);
      }, () => { if (token === generation) setVoices([]); });
    };
    const timer = setTimeout(refresh, 0);
    synth?.addEventListener("voiceschanged", refresh);
    return () => { generation++; clearTimeout(timer); synth?.removeEventListener("voiceschanged", refresh); };
  }, []);
  function update(patch: Partial<Settings>) {
    if (patch.enabled !== undefined) change({narration:patch.enabled});
    if (patch.voice !== undefined) change({voice:patch.voice || null});
    if (patch.volume !== undefined) change({volume:Math.round(10*patch.volume)});
    if (patch.speed !== undefined) change({speed:patch.speed});
  }
  return <Speech.Provider value={{settings, voices, update, ended:ended || sessionEnded, withdrawn}}>
    {children}
  </Speech.Provider>;
}

export function SpeechSettings() {
  const {settings, voices, update} = useContext(Speech);
  return <fieldset className="grid min-w-0 gap-2 text-sm">
    <legend className="font-semibold">Narration</legend>
    <label><input type="checkbox" checked={settings.enabled}
      onChange={e => update({enabled:e.target.checked})} /> Allow read aloud</label>
    <label>Device voice
      <select className="field w-full min-w-0" value={settings.voice} onChange={e => update({voice:e.target.value})}>
        <option value="">Automatic · English</option>
        {settings.voice && !voices.some(v => v.id === settings.voice) &&
          <option value={settings.voice}>Selected voice unavailable</option>}
        {voices.map((v,i) => <option key={i} value={v.id}>{v.device.name || "Device voice"} · {v.device.lang}</option>)}
      </select>
    </label>
    <label>Playback speed
      <select className="field w-full" value={settings.speed} onChange={e => update({speed:Number(e.target.value) as Settings["speed"]})}>
        {[0.75,1,1.25,1.5].map(n => <option key={n} value={n}>{n}× guide pace</option>)}
      </select>
    </label>
    <label>Volume {Math.round(settings.volume*100)}%
      <input className="block w-full" type="range" min="0" max="1" step="0.1" value={settings.volume}
        onChange={e => update({volume:Number(e.target.value)})} />
    </label>
    <p>Read aloud uses voices marked local by your browser. Changing settings stops playback.</p>
  </fieldset>;
}

function useVoiceSession() {
  const current = useRef<ReturnType<VoiceProvider["narrate"]>>(null);
  const [status, setStatus] = useState<VoiceEvent | "idle">("idle");
  const mounted = useRef(false);
  const cancel = useCallback(() => current.current?.cancel(), []);
  useLayoutEffect(() => {
    mounted.current = true;
    window.addEventListener("pagehide", cancel);
    const hidden = () => { if (document.hidden) cancel(); };
    document.addEventListener("visibilitychange", hidden);
    return () => {
      mounted.current = false;
      window.removeEventListener("pagehide", cancel);
      document.removeEventListener("visibilitychange", hidden);
      cancel();
    };
  }, [cancel]);
  return {
    cancel,
    pause: () => current.current?.pause?.(),
    resume: () => current.current?.resume?.(),
    finish: () => current.current?.finish(),
    connect: (open: (observe: (event: VoiceEvent) => void) => NonNullable<typeof current.current>) => {
      try { current.current = open((event) => { if (mounted.current) setStatus(event); }); }
      catch { if (mounted.current) setStatus("unavailable"); }
    },
    status,
    busy: status === "paused" || status === "starting" || status === "active",
  };
}

export function VoiceDictation(props: { disabled: boolean; onConfirm: (text: string) => void }) {
  return useContext(Speech).ended ? null : <Dictation {...props} />;
}

function Dictation({ disabled, onConfirm }: { disabled: boolean; onConfirm: (text: string) => void }) {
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

type NarrationProps = { text: string; label: string; role?: AgentRole; sourced?: boolean };

export function VoiceNarration(props: NarrationProps) {
  const {settings, ended, withdrawn} = useContext(Speech);
  if (ended || !settings.enabled) return null;
  if (withdrawn && props.sourced) return <p className="text-sm">Source access changed. Reload to check access before listening.</p>;
  return <Playback key={props.text} {...props} />;
}

function Playback({text, label, role}: NarrationProps) {
  const voice = useVoiceSession();
  const guide = useGuide();
  const profile = profileFor(guide);
  const {settings, voices} = useContext(Speech);
  const chosen = settings.voice ? voices.find(v => v.id === settings.voice) : voices[0];
  const paused = voice.status === "paused";
  const active = voice.status === "active";
  const ready = chosen && profile && text.trim() && text.length <= 6000 && settings.volume > 0;
  const message = active ? "Speaking." : paused ? "Narration paused."
    : voice.status === "starting" ? "Preparing narration…"
    : voice.status === "failed" || voice.status === "unavailable" ? "Local narration could not play. The text is still available."
    : voice.status === "finished" ? "Narration complete." : voice.status === "cancelled" ? "Narration stopped." : "";
  return <section className="flex min-w-0 flex-wrap items-center gap-2 text-sm" aria-label={label}>
    {!ready && !voice.busy && <p className="text-muted-foreground">
      {!chosen || !profile ? "No compatible on-device voice is available. The text is still available."
        : !settings.volume ? "Narration muted. Adjust volume in Account menu." : "Read aloud unavailable for this passage."}
    </p>}
    {(voice.busy || ready) && <button type="button" className="control" onClick={() => {
      if (voice.busy) return voice.cancel();
      if (ready) voice.connect(observe => browserVoice.narrate(text, observe, {
        voice: voiceId(chosen.device), rate: profile[0]*settings.speed, pitch: profile[1], volume: settings.volume,
      }));
    }}>{voice.busy ? "Stop narration" : label}</button>}
    {(active || paused) && <button type="button" className="control" onClick={paused ? voice.resume : voice.pause}>
      {paused ? "Resume narration" : "Pause narration"}
    </button>}
    {role && voice.busy && <AgentPortrait role={role} speaking={active} />}
    {voice.busy && <CurrentPortrait expression={active ? "explaining" : paused ? "neutral" : "waiting"} />}
    {voice.busy && guide && <span>Reading with {guide.name}</span>}
    <span role="status">{message}</span>
  </section>;
}
