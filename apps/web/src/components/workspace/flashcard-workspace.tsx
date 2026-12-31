"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { CardGeneration } from "@/components/workspace/card-generation";
import { DeckReview } from "@/components/workspace/deck-review";
import { RevisionSummary } from "@/components/workspace/revision-summary";
import { decodeCards, encodeCards, maxCsvBytes } from "@/lib/card-csv";
import { studyRequest, StudyRequestError } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Deck = components["schemas"]["DeckView"];
type Card = components["schemas"]["CardView"];
type Content = components["schemas"]["CardContent"];

const path = "/api/classroom/study/decks";
const blank: Content = { version: 1, kind: "question", prompt: "", answer: "" };
const kinds = { question: "Question and answer", cloze: "Cloze deletion", formula: "Formula" };

export function FlashcardWorkspace() {
  const [decks, setDecks] = useState<Deck[]>();
  const [selected, select] = useState("");
  const [cardList, setCardList] = useState<{ deck: string; cards: Card[] }>();
  const [title, setTitle] = useState("");
  const [rename, setRename] = useState("");
  const [draft, setDraft] = useState<Content>(blank);
  const [editing, setEditing] = useState<Card>();
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [transfer, setTransfer] = useState("");
  const [retry, setRetry] = useState(0);
  const [reviewRevision, updateReview] = useState(0);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const active = useRef<AbortController>(null);
  const keys = useRef(new Map<string, { body: string; key: string }>());
  const deck = decks?.find((row) => row.id === selected);
  const deckPath = path + "/" + selected;
  const cardsPath = deckPath + "/cards";
  const cards = cardList?.deck === selected ? cardList.cards : undefined;

  useEffect(() => {
    const controller = new AbortController();
    void studyRequest<Deck[]>(path, { signal: controller.signal }).then((rows) => {
      if (!controller.signal.aborted) setDecks(rows);
    }, () => {
      if (!controller.signal.aborted) setError("Could not load your decks.");
    });
    return () => { controller.abort(); active.current?.abort(); };
  }, [retry]);

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    void studyRequest<Card[]>(cardsPath, { signal: controller.signal }).then((rows) => {
      if (!controller.signal.aborted) setCardList({ deck: selected, cards: rows });
    }, () => {
      if (!controller.signal.aborted) setError("Could not load cards for this deck.");
    });
    return () => controller.abort();
  }, [cardsPath, retry, selected]);

  function open(row?: Deck) {
    setTransfer("");
    select(row?.id ?? "");
    setRename(row?.title ?? "");
    setCardList(undefined);
    setEditing(undefined);
    setDraft(blank);
    setQuery("");
    setError("");
    setNotice("");
  }

  async function run(action: (signal: AbortSignal) => Promise<void>, success: string) {
    if (active.current) return;
    const controller = new AbortController();
    active.current = controller;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await action(controller.signal);
      if (!controller.signal.aborted) { setNotice(success); updateReview((value) => value + 1); }
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof StudyRequestError && failure.status === 409
        ? "This change conflicts with a duplicate, a limit, or a newer version. Reload and check your saved cards."
        : "Could not save this change. You can try again.");
    } finally {
      active.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  async function post<T>(url: string, value: object, signal: AbortSignal) {
    const body = JSON.stringify(value);
    let receipt = keys.current.get(url);
    if (!receipt || receipt.body !== body) {
      receipt = { body, key: crypto.randomUUID() };
      keys.current.set(url, receipt);
    }
    const result = await studyRequest<T>(url, {
      method: "POST", body, signal,
      headers: { "Content-Type": "application/json", "Idempotency-Key": receipt.key },
    });
    keys.current.delete(url);
    signal.throwIfAborted();
    return result;
  }

  function showCards(rows: Card[]) {
    setCardList({ deck: selected, cards: rows });
  }

  const term = query.trim().toLowerCase();
  const [deckQuery, setDeckQuery] = useState("");
  const visibleDecks = decks?.filter((row) => row.title.toLowerCase().includes(deckQuery.trim().toLowerCase()));
  const matches = cards?.filter(({ content }) =>
    [content.prompt, content.answer, kinds[content.kind]].some((text) => text.toLowerCase().includes(term)));

  return <>
    <header className="grid gap-2">
      <h1 className="text-4xl font-bold tracking-tight">Flashcards</h1>
      <p className="text-muted-foreground">Organize private decks and practice recalling what you learned.</p>
    </header>
    <RevisionSummary revision={reviewRevision} openDeck={(id) => {
      const row = decks?.find((item) => item.id === id);
      if (!active.current && row && id !== selected) open(row);
    }} />
    {error && <section className="surface grid gap-2 p-4">
      <p role="alert">{error}</p>
      <button type="button" className="control justify-self-start" disabled={busy}
        onClick={() => { setError(""); setRetry(retry + 1); }}>Reload flashcards</button>
    </section>}
    {notice && <p role="status">{notice}</p>}
    <section className="grid min-w-0 items-start gap-5 xl:grid-cols-[minmax(15rem,1fr)_minmax(0,2fr)]">
      <section className="surface grid min-w-0 gap-4 p-5" aria-labelledby="deck-library">
        <h2 id="deck-library" className="text-xl font-semibold">Your decks</h2>
        <form className="grid gap-2" onSubmit={(event) => {
          event.preventDefault();
          void run(async (signal) => {
            const created = await post<Deck>(path, { title }, signal);
            setDeckQuery("");
            setDecks((previous) => [created, ...(previous?.filter((row) => row.id !== created.id) ?? [])]);
            setTitle("");
            open(created);
          }, "Deck created.");
        }}>
          <label htmlFor="new-deck">New deck name</label>
          <input id="new-deck" className="field w-full" maxLength={120} required value={title}
            onChange={(event) => setTitle(event.target.value)} />
          <button className="action justify-self-start" disabled={busy || !decks}>Create deck</button>
        </form>
        {!decks && !error && <p role="status">Loading decks…</p>}
        {decks?.length === 0 && <p>No decks yet.</p>}
        {!!decks?.length && <label className="grid gap-2">Find a deck
          <input type="search" className="field w-full" value={deckQuery} onChange={(event) => setDeckQuery(event.target.value)} />
        </label>}
        {!!decks?.length && !visibleDecks?.length && <p role="status">No matching decks.</p>}
        {Boolean(decks?.length) && <ul className="grid gap-2">
          {visibleDecks?.map((row) => <li key={row.id}>
            <button type="button" className="control w-full justify-start text-left [overflow-wrap:anywhere]"
              aria-pressed={row.id === selected} disabled={busy}
              onClick={() => { if (row.id !== selected) open(row); }}>{row.title}</button>
          </li>)}
        </ul>}
      </section>
      {deck && <section className="surface grid min-w-0 gap-5 p-5" aria-labelledby="active-deck">
        <nav className="flex flex-wrap gap-2" aria-label="Deck tools">
          {cards && <a className="control" href="#due-review">Review due cards</a>}
          <a className="control" href="#card-generation">Draft tools</a>
          <a className="control" href="#deck-cards">Browse cards</a>
        </nav>
        <h2 id="active-deck" className="text-2xl font-bold [overflow-wrap:anywhere]">{deck.title}</h2>
        <form className="grid gap-2" onSubmit={(event) => {
          event.preventDefault();
          void run(async (signal) => {
            const updated = await post<Deck>(deckPath + "/title", { title: rename }, signal);
            setDecks((previous) => previous?.map((row) => row.id === updated.id ? updated : row));
          }, "Deck renamed.");
        }}>
          <label htmlFor="deck-title">Deck name</label>
          <input id="deck-title" className="field w-full" maxLength={120} required value={rename}
            onChange={(event) => setRename(event.target.value)} />
          <section className="flex flex-wrap gap-2">
            <button className="control" disabled={busy || rename.trim() === deck.title}>Rename deck</button>
            <button type="button" className="control" disabled={busy} onClick={() => {
              if (!window.confirm("Delete this deck and all of its cards?")) return;
              void run(async (signal) => {
                await studyRequest<void>(deckPath, { method: "DELETE", signal });
                signal.throwIfAborted();
                setDecks((previous) => previous?.filter((row) => row.id !== deck.id));
                open();
              }, "Deck and cards deleted.");
            }}>Delete deck</button>
          </section>
        </form>
        <form className="grid gap-2 border-t border-border pt-4" onSubmit={(event) => {
          event.preventDefault();
          void run(async (signal) => {
            const row = editing
              ? await post<Card>(cardsPath + "/" + editing.id + "/edit", { revision: editing.revision, content: draft }, signal)
              : await post<Card>(cardsPath, draft, signal);
            showCards([row, ...(cards?.filter((item) => item.id !== row.id) ?? [])]);
            setDraft(blank);
            setEditing(undefined);
          }, editing ? "Card updated." : "Card added.");
        }}>
          <h3 className="text-lg font-semibold">{editing ? "Edit card" : "Add a card"}</h3>
          {editing && <p className="revision-hint">Changing card content restarts its schedule. Earlier ratings stay in review history.</p>}
          <label htmlFor="card-kind">Card type</label>
          <select id="card-kind" className="field" value={draft.kind} onChange={(event) =>
            setDraft({ ...draft, kind: event.target.value as Content["kind"] })}>
            {Object.entries(kinds).map(([kind, label]) => <option key={kind} value={kind}>{label}</option>)}
          </select>
          <label htmlFor="card-prompt">Prompt</label>
          {draft.kind === "cloze" && <p id="cloze-help" className="text-sm">Use one [...] for the missing text.</p>}
          <textarea id="card-prompt" className="field w-full" required maxLength={500}
            aria-describedby={draft.kind === "cloze" ? "cloze-help" : undefined}
            value={draft.prompt} onChange={(event) => setDraft({ ...draft, prompt: event.target.value })} />
          <label htmlFor="card-answer">{draft.kind === "formula" ? "Formula or explanation" : "Answer"}</label>
          <textarea id="card-answer" className="field w-full" required maxLength={1800} value={draft.answer}
            onChange={(event) => setDraft({ ...draft, answer: event.target.value })} />
          <section className="flex flex-wrap gap-2">
            <button className="action" disabled={busy || !cards || (draft.kind === "cloze" && draft.prompt.split("[...]").length !== 2)}>
              {editing ? "Save card" : "Add card"}
            </button>
            {editing && <button type="button" className="control" disabled={busy}
              onClick={() => { setEditing(undefined); setDraft(blank); }}>Cancel edit</button>}
          </section>
        </form>
        <section className="grid gap-2 border-t border-border pt-4" aria-labelledby="card-transfer">
          <h3 id="card-transfer" className="text-lg font-semibold">Transfer manual cards</h3>
          <p>Use UTF-8 CSV with kind, prompt and answer columns. Up to 100 cards and 1 MiB. Existing matches are skipped.</p>
          <button type="button" className="control justify-self-start" disabled={busy || !cards?.some((row) => !row.provenance)}
            onClick={() => {
              const manual = cards?.filter((row) => !row.provenance).map((row) => row.content) ?? [];
              const url = URL.createObjectURL(new Blob([encodeCards(manual)], { type: "text/csv;charset=utf-8" }));
              const link = document.createElement("a");
              link.href = url; link.download = "manual-flashcards.csv"; link.click();
              window.setTimeout(() => URL.revokeObjectURL(url), 1000);
            }}>Export manual cards</button>
          <label htmlFor="import-cards">Import cards from CSV</label>
          <input id="import-cards" type="file" accept=".csv,text/csv" disabled={busy || !cards}
            onChange={(event) => {
              const file = event.target.files?.[0];
              event.target.value = "";
              if (!file || !cards) return;
              void run(async (signal) => {
                let added = 0, skipped = 0;
                setTransfer("");
                try {
                  if (file.size > maxCsvBytes) throw new Error("Choose a CSV of at most 1 MiB.");
                  const rows = decodeCards(new TextDecoder("utf-8", { fatal: true }).decode(await file.arrayBuffer()));
                  const fingerprint = (c: Content) => JSON.stringify([c.kind, c.prompt, c.answer]);
                  const saved = await studyRequest<Card[]>(cardsPath, { signal });
                  const seen = new Set(saved.map((row) => fingerprint(row.content)));
                  const incoming = new Set(rows.map(fingerprint).filter((key) => !seen.has(key)));
                  if (saved.length + incoming.size > 100) throw new Error("This import would exceed 100 cards in the deck.");
                  for (const content of rows) {
                    const key = fingerprint(content);
                    if (seen.has(key)) { skipped++; continue; }
                    const row = await post<Card>(cardsPath, content, signal);
                    saved.unshift(row); seen.add(key); added++;
                    showCards([...saved]);
                  }
                  setTransfer(added + " imported, " + skipped + " duplicates skipped.");
                } catch (failure) {
                  if (!signal.aborted) setTransfer(added + " imported before stopping. " +
                    (failure instanceof StudyRequestError ? "Reload and retry the file." :
                      failure instanceof Error ? failure.message : "Could not read CSV."));
                  throw failure;
                }
              }, "Import complete.");
            }} />
          {transfer && <p role="status">{transfer}</p>}
        </section>
        <CardGeneration key={selected} path={deckPath + "/card-jobs"} disabled={busy || !cards}
          onAccepted={(row) => {
            updateReview((value) => value + 1);
            setCardList((previous) => previous?.deck === selected
              ? { deck: selected, cards: [row, ...previous.cards.filter((item) => item.id !== row.id)] }
              : previous);
          }} />
        {cards && <DeckReview key={selected + ":" + cards.map((card) => card.id + "/" + card.revision).join(",")}
          path={deckPath} onReview={() => updateReview((value) => value + 1)} />}
        <section className="grid min-w-0 gap-3" aria-labelledby="deck-cards">
          <h3 id="deck-cards" className="text-lg font-semibold">Cards</h3>
          <label htmlFor="card-search">Search cards</label>
          <input id="card-search" type="search" maxLength={120} className="field w-full" value={query}
            onChange={(event) => setQuery(event.target.value)} />
          {!cards && !error && <p role="status">Loading cards…</p>}
          {cards && !matches?.length && <p>{term ? "No cards match your search." : "No cards in this deck yet."}</p>}
          <ul className="grid min-w-0 gap-3">
            {matches?.map((card) => <li key={card.id} className="grid min-w-0 gap-2 rounded-xl border border-border p-4">
              <p className="text-sm text-muted-foreground">{kinds[card.content.kind]}</p>
              <p className="whitespace-pre-wrap font-semibold [overflow-wrap:anywhere]">{card.content.prompt}</p>
              {!card.provenance && <p className="study-kicker">Manual card · Revision {card.revision}</p>}
              {card.provenance?.citation ? <Link className="underline text-sm" href={`/study?document=${card.provenance.citation.document_id}&page=${card.provenance.citation.page}`}>Source page {card.provenance.citation.page}</Link> : card.provenance && <p className="text-sm text-muted-foreground">
                From a {card.provenance.source_kind === "lesson" ? "completed lesson" : card.provenance.source_kind === "note" ? "study note" : card.provenance.source_kind === "mistake" ? "verified assessment mistake" : card.provenance.source_kind === "misconception" ? "tentative misconception" : card.provenance.source_kind === "documents" ? "private document (page unavailable)" : "reviewed topic"} · Source excerpt {card.provenance.evidence}
              </p>}
              <details>
                <summary className="cursor-pointer">Reveal answer</summary>
                <p className="mt-2 whitespace-pre-wrap [overflow-wrap:anywhere]">{card.content.answer}</p>
              </details>
              <section className="flex flex-wrap gap-2">
                <button type="button" className="control" disabled={busy} onClick={() => {
                  setEditing(card);
                  setDraft(card.content);
                  document.getElementById("card-prompt")?.focus();
                }}>Edit card</button>
                <button type="button" className="control" disabled={busy} onClick={() => {
                  if (!window.confirm("Delete this card?")) return;
                  void run(async (signal) => {
                    await post<void>(cardsPath + "/" + card.id + "/remove", { revision: card.revision }, signal);
                    showCards(cards?.filter((item) => item.id !== card.id) ?? []);
                    if (editing?.id === card.id) { setEditing(undefined); setDraft(blank); }
                  }, "Card deleted.");
                }}>Delete card</button>
              </section>
            </li>)}
          </ul>
        </section>
      </section>}
    </section>
  </>;
}
