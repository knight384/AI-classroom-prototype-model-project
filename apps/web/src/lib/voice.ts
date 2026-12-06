export const transcriptLimit = 500;

type VoiceEvent = "starting" | "active" | "finished" | "unavailable";
type Observe = (event: VoiceEvent) => void;
type Session = { finish(): void; cancel(): void };

export interface VoiceProvider {
  canTranscribe(): boolean;
  canNarrate(): boolean;
  transcribe(observe: Observe, transcript: (text: string) => void): Session;
  narrate(text: string, observe: Observe): Session;
}

interface LocalRecognition extends EventTarget {
  processLocally: boolean;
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

function localVoice() {
  const language = document.documentElement.lang.toLowerCase().split("-")[0] || "en";
  return window.speechSynthesis?.getVoices()?.find((voice) =>
    voice.localService && voice.lang.toLowerCase().split("-")[0] === language);
}

let cancelCurrent: (() => void) | undefined;

function session(observe: Observe, abort: () => void, finish: () => void, seconds: number) {
  cancelCurrent?.();
  let live = true;
  function complete(event: "finished" | "unavailable", notify = true) {
    if (!live) return;
    live = false;
    clearTimeout(deadline);
    if (cancelCurrent === cancel) cancelCurrent = undefined;
    if (notify) observe(event);
  }
  function cancel() {
    if (!live) return;
    complete("finished");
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
    fail: () => { if (live) { complete("unavailable"); abort(); } },
    handle: { finish: () => { if (live) finish(); }, cancel },
  };
}

export const browserVoice: VoiceProvider = {
  canTranscribe: () => Boolean(recognition()),
  canNarrate: () => Boolean(window.SpeechSynthesisUtterance && localVoice()),
  transcribe(observe, transcript) {
    const Engine = recognition();
    if (!Engine) throw new Error("Local dictation unavailable");
    const engine = new Engine();
    engine.processLocally = true;
    engine.continuous = false;
    engine.interimResults = false;
    const state = session(observe, () => engine.abort(), () => {
      try { engine.stop(); } catch { state.fail(); }
    }, 30);
    engine.addEventListener("audiostart", () => { if (state.isLive()) observe("active"); });
    engine.addEventListener("end", () => state.complete("finished"));
    engine.addEventListener("error", () => state.complete("unavailable"));
    engine.addEventListener("result", (event) => {
      if (!state.isLive()) return;
      const result = (event as Event & {
        results: ArrayLike<{ isFinal: boolean; 0: { transcript: string } }>;
      }).results[0];
      if (result?.isFinal) transcript(result[0].transcript.trim().slice(0, transcriptLimit));
    });
    try { engine.start(); } catch { state.fail(); }
    return state.handle;
  },
  narrate(text, observe) {
    const voice = localVoice();
    const spoken = text.trim();
    if (!voice || !spoken || spoken.length > 6000) throw new Error("Local narration unavailable");
    const audio = new SpeechSynthesisUtterance(spoken);
    audio.voice = voice;
    audio.lang = voice.lang;
    const state = session(observe, () => window.speechSynthesis.cancel(), () => {
      window.speechSynthesis.cancel();
      state.complete("finished");
    }, 120);
    audio.onstart = () => { if (state.isLive()) observe("active"); };
    audio.onend = () => state.complete("finished");
    audio.onerror = () => state.complete("unavailable");
    try { window.speechSynthesis.speak(audio); } catch { state.fail(); }
    return state.handle;
  },
};
