export const transcriptLimit = 500;

type Failure = "failed" | "unavailable" | "permission-denied" | "language-unavailable" | "no-speech";
export type VoiceEvent = "starting" | "active" | "paused" | "cancelled" | "finished" | Failure;
type Observe = (event: VoiceEvent) => void;
type Session = { pause?(): void; resume?(): void; finish(): void; cancel(): void };

export interface VoiceProvider {
  canTranscribe(): boolean;
  canNarrate(): boolean;
  transcribe(observe: Observe, transcript: (text: string) => void): Session;
  narrate(text: string, observe: Observe, options: SpeechOptions): Session;
}

interface LocalRecognition extends EventTarget {
  processLocally: boolean;
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  start(): void;
  stop(): void;
  abort(): void;
}

type BrowserVoice = Window & {
  SpeechRecognition?: new () => LocalRecognition;
  webkitSpeechRecognition?: new () => LocalRecognition;
};

function recognition() {
  const browser = window as BrowserVoice;
  const Engine = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
  return Engine && "processLocally" in Engine.prototype ? Engine : undefined;
}

// Presentation only. Keys must belong to the reviewed original catalog.
const profiles = {
  "nera-vale": [1, 1], "tavi-reed": [1, 1.05], "oren-pike": [0.96, 0.98],
  "luma-crest": [0.9, 1], "kit-fen": [1.08, 1.04], "sera-holt": [1.02, 1],
  "ivo-dune": [0.92, 0.96],
} as const;

export function profileFor(guide?: {collection: string; id: string}) {
  if (!guide) return [1, 1] as const;
  if (guide.collection !== "original" || !Object.hasOwn(profiles, guide.id)) return;
  return profiles[guide.id as keyof typeof profiles];
}

type SpeechOptions = { voice: string; rate: number; pitch: number; volume: number };
export const voiceId = (voice: SpeechSynthesisVoice) =>
  JSON.stringify([voice.voiceURI, voice.lang, voice.name]);

export function localVoices() {
  try {
    const language = document.documentElement.lang.toLowerCase().split("-")[0] || "en";
    return window.speechSynthesis?.getVoices().filter(v =>
      v.localService === true && v.lang.toLowerCase().split("-")[0] === language) ?? [];
  } catch { return []; }
}

let cancelCurrent: (() => void) | undefined;

export function stopVoice() {
  cancelCurrent?.();
}

function session(observe: Observe, abort: () => void, finish: () => void, seconds: number) {
  cancelCurrent?.();
  let live = true;
  function complete(event: "finished" | "cancelled" | Failure) {
    if (!live) return;
    live = false;
    clearTimeout(deadline);
    if (cancelCurrent === cancel) cancelCurrent = undefined;
    observe(event);
  }
  function cancel() {
    if (!live) return;
    complete("cancelled");
    abort();
  }
  const deadline = window.setTimeout(() => {
    complete("unavailable");
    abort();
  }, seconds * 1000);
  cancelCurrent = cancel;
  observe("starting");
  return {
    complete,
    isLive: () => live,
    fail: (reason: Failure = "unavailable") => { if (live) { complete(reason); abort(); } },
    handle: { finish: () => { if (live) finish(); }, cancel },
  };
}

export const browserVoice: VoiceProvider = {
  canTranscribe: () => Boolean(recognition()),
  canNarrate: () => Boolean(window.SpeechSynthesisUtterance && localVoices().length),
  transcribe(observe, transcript) {
    const Engine = recognition();
    if (!Engine) throw new Error("Local dictation unavailable");
    const engine = new Engine();
    engine.processLocally = true;
    if (!engine.processLocally) throw new Error("Local dictation unavailable");
    engine.lang = document.documentElement.lang || "en-US";
    engine.continuous = false;
    engine.interimResults = false;
    const state = session(observe, () => engine.abort(), () => {
      try { engine.stop(); } catch { state.fail(); }
    }, 30);
    engine.addEventListener("audiostart", () => { if (state.isLive()) observe("active"); });
    let resultText = "";
    engine.addEventListener("end", () => {
      if (!state.isLive()) return;
      if (resultText) transcript(resultText);
      state.complete(resultText ? "finished" : "no-speech");
    });
    engine.addEventListener("error", (event) => {
      const { error } = event as Event & { error?: string };
      if (error === "not-allowed" || error === "service-not-allowed") state.fail("permission-denied");
      else if (error === "language-not-supported") state.fail("language-unavailable");
      else if (error === "no-speech") state.fail("no-speech");
      else state.fail();
    });
    engine.addEventListener("result", (event) => {
      if (!state.isLive()) return;
      const result = (event as Event & {
        results: ArrayLike<{ isFinal: boolean; 0: { transcript: string } }>;
      }).results[0];
      if (result?.isFinal) resultText = result[0].transcript.trim().slice(0, transcriptLimit);
    });
    try { engine.start(); } catch { state.fail(); }
    return state.handle;
  },
  narrate(text, observe, options) {
    const voice = localVoices().find(v => voiceId(v) === options.voice);
    const spoken = text.trim();
    if (!voice || !spoken || spoken.length > 6000 || !options.volume)
      throw new Error("Local narration unavailable");
    const synth = window.speechSynthesis;
    const audio = new SpeechSynthesisUtterance(spoken);
    audio.voice = voice;
    audio.lang = voice.lang;
    audio.rate = options.rate;
    audio.pitch = options.pitch;
    audio.volume = options.volume;
    let started = false;
    let paused = false;
    const changed = () => {
      if (!localVoices().some(v => voiceId(v) === options.voice)) state.fail();
    };
    const state = session(event => {
      if (event !== "starting") {
        synth.removeEventListener("voiceschanged", changed);
        audio.onstart = audio.onend = audio.onerror = audio.onpause = audio.onresume = null;
      }
      observe(event);
    }, () => {
      synth.cancel();
      if (synth.paused) synth.resume();
    }, () => state.handle.cancel(), 120);
    synth.addEventListener("voiceschanged", changed);
    audio.onstart = () => {
      if (!state.isLive() || started) return;
      started = true;
      observe("active");
    };
    audio.onpause = () => {
      if (!state.isLive() || !started || paused) return;
      paused = true;
      observe("paused");
    };
    audio.onresume = () => {
      if (!state.isLive() || !started || !paused) return;
      paused = false;
      observe("active");
    };
    audio.onend = () => state.complete("finished");
    audio.onerror = () => state.fail("failed");
    try { synth.speak(audio); } catch { state.fail("failed"); }
    return {
      ...state.handle,
      pause() {
        if (state.isLive() && started && !paused) {
          try { synth.pause(); } catch { state.fail("failed"); }
        }
      },
      resume() {
        if (state.isLive() && paused) {
          try { synth.resume(); } catch { state.fail("failed"); }
        }
      },
    };
  },
};
