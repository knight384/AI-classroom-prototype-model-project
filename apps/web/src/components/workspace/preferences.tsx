"use client";

import { useCallback, useLayoutEffect, useRef, useState } from "react";
import { catalog } from "@/lib/guides.generated";
import type { components } from "@/types/api.generated";
import { onWithdrawal } from "@/lib/withdrawal";
import { stopVoice } from "@/lib/voice";
import { valid } from "./guide-picker";

type View = components["schemas"]["PreferenceView"];
export type Settings = View["settings"];
type Phase = "loading" | "ready" | "loadingFailed" | "saving" | "saved" | "failed" | "conflict" | "ended";
const endpoint = "/api/classroom/me/preferences";
const defaults: Settings = {
  version:1, guide:null, text_only:false, narration:true, speed:1, volume:10, voice:null, language:"en",
};
const resolve = (ref: Settings["guide"]) => catalog.entries.find(item =>
  item.collection === ref?.collection && item.id === ref.character);

async function checked(response: Response): Promise<View> {
  const view: View = await response.json();
  const s = view.settings;
  if (s.version !== 1 || s.language !== "en" || typeof s.narration !== "boolean" ||
    typeof s.text_only !== "boolean" || !Number.isInteger(s.volume) || s.volume < 0 || s.volume > 10 ||
    ![0.75,1,1.25,1.5].includes(s.speed) || (s.voice !== null && !/^[a-f0-9]{64}$/.test(s.voice)) ||
    (view.revision !== null && typeof view.revision !== "string")) throw Error("Invalid preferences");
  if (s.guide && (!resolve(s.guide) || !await valid())) {
    return {...view, unavailable:true, settings:{...s,guide:null}};
  }
  return view;
}

export function usePreferences(scope?: string) {
  const [saved, setSaved] = useState<View>();
  const [draft, setDraft] = useState<Partial<Settings>>({});
  const [phase, setPhase] = useState<Phase>("loading");
  const active = useRef<AbortController | null>(null);
  const confirmation = useRef<HTMLDialogElement>(null);
  const closed = useRef(false);
  const key = useRef("");
  const channel = useRef<BroadcastChannel | null>(null);
  const refreshPending = useRef(false);
  const edited = useRef(false);
  const settings = {...(saved?.settings ?? defaults), ...draft};

  const end = useCallback(() => {
    closed.current = true;
    active.current?.abort();
    key.current = "";
    stopVoice();
    setDraft({});
    setSaved(undefined);
    setPhase("ended");
  }, []);

  const request = useCallback(async (change?: {revision:View["revision"];settings:Settings}) => {
    if (!scope || closed.current || active.current) return;
    const controller = new AbortController();
    active.current = controller;
    const headers = new Headers({"X-Preference-Scope":scope});
    setPhase(change ? "saving" : "loading");
    try {
      if (change) {
        key.current ||= crypto.randomUUID();
        headers.set("Idempotency-Key",key.current);
        headers.set("Content-Type","application/json");
      }
      const response = await fetch(endpoint,{
        method:change ? "POST" : "GET", headers, cache:"no-store", redirect:"error",
        signal:AbortSignal.any([controller.signal,AbortSignal.timeout(10000)]),
        body:change ? JSON.stringify(change) : undefined,
      });
      if (controller.signal.aborted) return;
      if ([401,403].includes(response.status)) return end();
      if (response.status === 409) {
        setPhase("conflict");
        return;
      }
      if (!response.ok) throw Error("Preferences unavailable");
      const result = await checked(response);
      if (controller.signal.aborted) return;
      // Preserve changes made during a slow GET. Writes snapshot the current draft.
      stopVoice();
      setSaved(result);
      if (change && key.current) {
        setDraft({});
        edited.current = false;
      }
      key.current = "";
      setPhase(change ? "saved" : "ready");
      if (change) channel.current?.postMessage("changed");
    } catch {
      if (!controller.signal.aborted) setPhase(change ? "failed" : "loadingFailed");
    } finally {
      if (active.current === controller) {
        active.current = null;
        if (refreshPending.current && !closed.current && !edited.current) {
          refreshPending.current = false;
          channel.current?.dispatchEvent(new MessageEvent("message",{data:"changed"}));
        }
      }
    }
  }, [scope,end]);

  useLayoutEffect(() => {
    closed.current = false;
    const unsubscribe = onWithdrawal(id => { if (id === "session-ended") end(); });
    const bus = scope && typeof BroadcastChannel !== "undefined"
      ? new BroadcastChannel("guide-settings-"+scope) : null;
    channel.current = bus;
    if (bus) bus.onmessage = event => {
      if (event.data !== "changed" || closed.current) return;
      // A notification carries no settings and grants no authority.
      if (edited.current) return;
      if (active.current) {
        refreshPending.current = true;
        return;
      }
      void request();
    };
    const resume = (event:PageTransitionEvent) => {
      if (event.persisted) window.location.reload();
    };
    window.addEventListener("pageshow",resume);
    const timer = setTimeout(() => void request(),0);
    return () => {
      window.removeEventListener("pageshow",resume);
      clearTimeout(timer);
      active.current?.abort();
      active.current = null;
      bus?.close();
      unsubscribe();
    };
  }, [scope,request,end]);

  function update(patch:Partial<Settings>) {
    if (closed.current) return;
    stopVoice();
    key.current = "";
    edited.current = true;
    setDraft(previous => ({...previous,...patch}));
    setPhase(current => current === "saved" ? "ready" : current);
  }

  function reload() {
    if (active.current) return;
    stopVoice();
    key.current = "";
    edited.current = false;
    setDraft({});
    setSaved(undefined);
    void request();
  }
  const dirty = Object.keys(draft).length > 0;
  const guide = resolve(settings.guide);
  const busy = phase === "saving" || phase === "loading";
  const canSave = Boolean(saved && !busy && phase !== "conflict" && dirty);
  const message = {
    loading:"Loading preferences…", loadingFailed:"Preferences unavailable. Changes are local.",
    ready:dirty ? "Unsaved changes" : "Preferences loaded", saving:"Saving preferences…",
    saved:dirty ? "Newer changes are unsaved." : "Preferences saved.",
    failed:"Save not confirmed. Retry or reload saved preferences.",
    conflict:"Preferences changed or guide unavailable. Reload saved preferences before editing again.",
    ended:"Session changed. Sign in again.",
  }[phase];

  function resetDefaults() {
    confirmation.current?.close();
    if (!active.current && !closed.current) update(defaults);
  }

  const controls = scope && <section className="grid gap-2 border-t border-border pt-3 text-sm" aria-label="Guide preferences">
    <p>Current guide · {guide?.name ?? "Role defaults"}</p>
    {saved && <p>Saved guide · {resolve(saved.settings.guide)?.name ?? "Role defaults"}</p>}
    {saved?.unavailable && <p>Saved choice unavailable. Using a safe fallback.</p>}
    <p role="status">{message}</p>
    {phase !== "ended" && <>
      <label><input type="checkbox" checked={settings.text_only}
        onChange={e=>update({text_only:e.target.checked})} /> Text-only portraits</label>
      <button type="button" className="action" aria-disabled={!canSave}
        onClick={()=>canSave && saved && void request({revision:saved.revision,settings})}>
        {phase==="failed" ? "Retry save" : "Save preferences"}
      </button>
      <button type="button" className="control" aria-disabled={busy} onClick={event=>{
          if (busy) return;
          event.currentTarget.focus();
          confirmation.current?.showModal();
        }}>Reset preferences</button>
      <dialog ref={confirmation} aria-labelledby="reset-title" aria-describedby="reset-details"
        className="surface m-auto max-h-[90dvh] w-[min(26rem,92vw)] overflow-auto p-5 text-foreground backdrop:bg-black/60"
        onKeyDown={event=>{if (event.key==="Escape") event.stopPropagation();}}>
        <h2 id="reset-title" className="text-lg font-bold">Reset guide preferences?</h2>
        <p id="reset-details" className="my-3">Replace local changes with the default guide, portrait and narration settings. Save separately to update your account.</p>
        <div className="flex flex-wrap gap-2">
          <button type="button" className="control" onClick={()=>confirmation.current?.close()}>Cancel</button>
          <button type="button" className="action" disabled={busy} onClick={resetDefaults}>Use defaults</button>
        </div>
      </dialog>
      <button type="button" className="control" aria-disabled={busy} onClick={reload}>
        {phase==="loadingFailed" ? "Retry loading" : "Reload saved preferences"}
      </button>
      <p className="text-muted-foreground">Save across devices. Reload discards local changes.</p>
    </>}
  </section>;
  return {guide,settings,update,controls,ended:phase==="ended"};
}
