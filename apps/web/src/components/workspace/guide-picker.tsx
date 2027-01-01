"use client";

import { createContext, useContext, useEffect, useRef, useState } from "react";
import type { Expression } from "@/lib/portrait-policy";
import { Portrait } from "./portrait";
import { catalog, digest } from "@/lib/guides.generated";
import { stopVoice } from "@/lib/voice";

type Entry = (typeof catalog.entries)[number];
type Reference = { collection: string; id: string };
export type GuidePreferences = { favorites: readonly Reference[]; recent: readonly Reference[] };
const key = (item: Reference) => item.collection + "/" + item.id;
const entries = catalog.entries;
const index = new Map(entries.map(item => [key(item), item]));
const size = 6;
const collections = new Map(entries.map(item => [item.collection, item.title]));
export const GuideContext = createContext<Entry | undefined>(undefined);
export const useGuide = () => useContext(GuideContext);

export function CurrentPortrait({expression}: {expression: Expression}) {
  const guide = useGuide();
  return guide ? <Portrait item={guide} expression={expression} /> : null;
}

export async function valid() {
  const bytes = new TextEncoder().encode(JSON.stringify(catalog));
  const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
  return Array.from(hash, n => n.toString(16).padStart(2, "0")).join("") === digest
    && catalog.version === 1 && index.size === entries.length && index.size > 0
    && entries.every(item => /^[a-z][a-z0-9-]*$/.test(item.collection)
      && /^[a-z][a-z0-9-]*$/.test(item.id) && item.asset === null);
}

export function GuidePicker({ current, apply }: {
  current?: Entry; apply: (entry?: Entry) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [ready, setReady] = useState<boolean>();
  const [preview, choose] = useState("");
  const [query, search] = useState("");
  const [filter, setFilter] = useState("");
  const [group, setGroup] = useState("");
  const [page, move] = useState(0);
  const paging = useRef(false);
  function changePage(next: number) {
    paging.current = true;
    move(next);
  }
  useEffect(() => {
    if (!paging.current) return;
    paging.current = false;
    dialog.current?.querySelector<HTMLInputElement>(".guide-grid input")?.focus();
  }, [page]);
  const matches = entries.filter(item => (!group || item.collection === group)
    && (!filter || item.style === filter)
    && [item.name, item.style, item.category, item.description].join(" ").toLowerCase().includes(query.trim().toLowerCase()));

  const visible = matches.slice(page * size, (page + 1) * size);
  const chosen = visible.find(item => key(item) === preview);

  function open() {
    setReady(undefined);
    choose(current ? key(current) : "");
    search(""); setFilter(""); setGroup("");
    move(current ? Math.floor(entries.indexOf(current) / size) : 0);
    dialog.current?.showModal();
    dialog.current?.querySelector("h2")?.focus();
    void valid().then(setReady, () => setReady(false));
  }
  function commit(next?: Entry) {
    if (next && (!ready || index.get(key(next)) !== next)) return;
    if (next !== current) { stopVoice(); apply(next); }
    dialog.current?.close();
  }

  return <>
    <button ref={trigger} className="guide-trigger quiet" aria-haspopup="dialog" onClick={open}>
      <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" stroke="currentColor" fill="none" strokeWidth="1.7">
        <path d="m2 8 10-5 10 5-10 5zM6 10v6q6 6 12 0v-6M22 8v9"/>
      </svg>
      {current ? <span><span className="sr-only sm:not-sr-only">Guide · </span>{current.name}</span> : "Choose guide"}
    </button>
    <dialog className="guide-dialog" ref={dialog} aria-labelledby="guide-title" onClose={() => trigger.current?.focus()}>
      <div className="guide-body">
        <header>
          <p className="text-sm font-semibold text-primary">Current · {current?.name ?? "Role defaults"}</p>
          <h2 tabIndex={-1} id="guide-title" className="text-2xl font-bold">Choose a study guide</h2>
          <p className="text-sm text-muted-foreground">Guides change how the AI tutor explains. Switching keeps your work and grades. Save preferences under account settings to keep your choice.</p>
        </header>
        {ready === undefined ? <p role="status">Checking guides…</p> : !ready ?
          <p role="alert">Guides unavailable. Continue with classroom roles.</p> : <>
          <div className="guide-filters">
            <label>Search guides<input type="search" className="field" value={query} onChange={e => { search(e.target.value); move(0); }} /></label>
            <label>Teaching style<select className="field" value={filter} onChange={e => { setFilter(e.target.value); move(0); }}>
              <option value="">All styles</option>
              {[...new Set(entries.map(item => item.style))].map(style => <option key={style}>{style}</option>)}
            </select></label>
            {collections.size > 1 && <label>Collection<select className="field" value={group} onChange={e => { setGroup(e.target.value); move(0); }}>
              <option value="">All collections</option>{Array.from(collections, ([id, label]) => <option value={id} key={id}>{label}</option>)}
            </select></label>}
          </div>
          <fieldset>
            <legend className="mb-3 font-semibold">{collections.get(group as Entry["collection"]) || (collections.size === 1 ? entries[0]?.title : "All collections")} · {matches.length}</legend>
            <div className="guide-grid">
              {visible.map(item =>
                <label key={key(item)} className="guide-option">
                  <input type="radio" name="guide" value={key(item)} checked={chosen === item} onChange={() => choose(key(item))}/>
                  <Portrait item={item} />
                  <span><strong>{item.name}</strong><span className="block text-sm text-primary">{item.style}</span>
                    <span className="block text-sm text-muted-foreground">{item.description}</span>
                    {item === current && <strong>Current guide</strong>}</span>
                </label>)}
            </div>
            {!matches.length && <p role="status">No matching guides. Change your search or style.</p>}
          </fieldset>
          {matches.length > size && <div className="flex flex-wrap items-center justify-between gap-2">
            <button className="control" disabled={!page} onClick={() => changePage(page - 1)}>Previous</button>
            <span aria-live="polite" aria-atomic="true">Page {page + 1} of {Math.ceil(matches.length / size)}</span>
            <button className="control" disabled={(page + 1) * size >= matches.length} onClick={() => changePage(page + 1)}>Next</button>
          </div>}
          {chosen && <Portrait item={chosen} preview />}
          <p role="status">{chosen ? "Preview · " + chosen.name + " — " + chosen.description : "Select a guide to preview."}</p>
          <details><summary className="cursor-pointer text-primary">Planned teaching capabilities</summary>
            <p>{catalog.capabilities.join(" · ")}</p></details>
        </>}
      </div>
      <footer className="flex flex-wrap items-center gap-3">
        <button className="quiet mr-auto" onClick={() => commit()}>Restore default</button>
        <button className="control" onClick={() => dialog.current?.close()}>Cancel</button>
        <button className="action" disabled={!ready || !chosen} onClick={() => commit(chosen)}>Apply</button>
      </footer>
    </dialog>
  </>;
}
