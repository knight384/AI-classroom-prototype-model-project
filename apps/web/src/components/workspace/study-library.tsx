"use client";

import Link from "next/link";
import { useEffect, useLayoutEffect, useRef, useState, type FormEvent } from "react";

import { LoadingPanel } from "@/components/workspace/states";
import { studyApi, StudyRequestError, type StudyDocument } from "@/lib/study-api";
import { studyMedia, studyUploadLimit } from "@/lib/study-files";

function Problem({ error }: { error: unknown }) {
  if (error instanceof StudyRequestError && error.status === 401) {
    return <p role="alert">Your session has expired. <Link className="underline" href="/auth/login">Sign in</Link></p>;
  }
  return <p role="alert">{error instanceof StudyRequestError ? error.message : "The request did not finish. Try again."}</p>;
}

function Preview({ document, initialPage, back }: { document: StudyDocument; initialPage: number; back: () => void }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => { heading.current?.focus(); }, []);
  const [page, setPage] = useState(initialPage);
  const [attempt, retry] = useState(0);
  const [result, setResult] = useState<{ page: number; attempt: number; text?: string; error?: unknown }>();
  useEffect(() => {
    const controller = new AbortController();
    window.history.replaceState(null, "", "/study?document=" + encodeURIComponent(document.id) + "&page=" + page);
    void studyApi.page(document.id, page, controller.signal).then(
      ({ text }) => { if (!controller.signal.aborted) setResult({ page, attempt, text }); },
      (error: unknown) => { if (!controller.signal.aborted) setResult({ page, attempt, error }); },
    );
    return () => controller.abort();
  }, [document.id, page, attempt]);
  useEffect(() => {
    function refresh() { retry((n) => n + 1); }
    window.addEventListener("focus", refresh);
    return () => window.removeEventListener("focus", refresh);
  }, []);
  const current = result?.page === page && result.attempt === attempt ? result : undefined;
  return <div className="study-reader">
    <section className="surface grid min-w-0 gap-4 p-5 sm:p-7" aria-labelledby="preview-title">
    <button className="control justify-self-start" onClick={back}>Back to documents</button>
    <h2 ref={heading} tabIndex={-1} id="preview-title" className="break-words text-xl font-bold">Extracted text · {document.name}</h2>
    <nav className="flex flex-wrap items-center gap-2" aria-label="Document pages">
      <button className="control" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous page</button>
      <p role="status">Page {page} of {document.page_count}</p>
      <button className="control" disabled={page === document.page_count} onClick={() => setPage(page + 1)}>Next page</button>
    </nav>
    {!current ? <LoadingPanel label="Loading extracted text…" /> : current.error ?
      <><Problem error={current.error} /><button className="control justify-self-start" onClick={() => retry(attempt + 1)}>Retry preview</button></> :
      <p className="mx-auto w-full max-w-[66ch] border-t border-border pt-5 text-lg leading-relaxed whitespace-pre-wrap [overflow-wrap:anywhere]">{current.text || "This page has no extracted text."}</p>}
    <p className="text-sm text-muted-foreground">Text view · Original formatting may differ.</p>
  </section>
  <aside className="surface grid content-start gap-3 p-5" aria-label="Study this document">
    <h3 className="font-semibold">Study this document</h3>
    {([["tutor", "Ask a question"], ["notes", "Create notes"], ["visuals", "Plan a diagram"]] as const).map(([path, label]) =>
      <Link key={path} prefetch={false} className="control" href={`/${path}?document=${encodeURIComponent(document.id)}`}>{label}</Link>)}
    <p className="text-sm text-muted-foreground">Uses the whole document as a source. Review your selection before generating.</p>
    <Link href={`/flashcards?document=${encodeURIComponent(document.id)}`} prefetch={false} className="underline">Choose a deck for practice</Link>
  </aside></div>;
}

export function StudyLibrary({ initialDocument, initialPage = 1 }: { initialDocument?: string; initialPage?: number }) {
  const lastPage = useRef<{ id: string; page: number } | null>(null);
  const [search, filter] = useState("");
  const [documents, setDocuments] = useState<StudyDocument[]>();
  const matches = documents?.filter((file) => file.name.toLowerCase().includes(search.trim().toLowerCase()));
  const [attempt, retry] = useState(0);
  const [loadError, setLoadError] = useState<unknown>();
  const [cooldown, setCooldown] = useState<number>();
  const restoreUploadFocus = useRef(false);
  const retryUpload = useRef<HTMLButtonElement>(null);
  const [actionError, setActionError] = useState<unknown>();
  const [selected, setSelected] = useState<StudyDocument>();
  const [sourcePage, setSourcePage] = useState(initialPage);
  const [removing, setRemoving] = useState<StudyDocument>();
  const [activity, setActivity] = useState<"upload" | "delete">();
  const [notice, setNotice] = useState("");
  useLayoutEffect(() => {
    if (!activity && restoreUploadFocus.current) {
      restoreUploadFocus.current = false;
      retryUpload.current?.focus();
    }
  }, [activity]);
  useEffect(() => {
    if (!cooldown) return;
    const timer = setTimeout(() => {
      setCooldown(undefined);
      setNotice((current) => current || "You can retry your upload.");
    }, cooldown * 1000);
    return () => clearTimeout(timer);
  }, [cooldown]);
  const uploadCommand = useRef<{ file: File; key: string } | undefined>(undefined);
  const pending = Boolean(documents?.some(({ status }) => status === "queued" || status === "processing"));
  const input = useRef<HTMLInputElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const operation = useRef<AbortController | null>(null);
  const trigger = useRef<HTMLButtonElement | null>(null);
  const focusAfterDelete = useRef(false);

  // A frame can run before React commits the row removal and re-enables the input.
  useLayoutEffect(() => {
    if (activity || !focusAfterDelete.current) return;
    focusAfterDelete.current = false;
    input.current?.focus();
  }, [activity, documents]);

  useEffect(() => {
    const controller = new AbortController();
    void studyApi.list(controller.signal).then(
      (value) => { if (!controller.signal.aborted) {
        setDocuments(value);
        setSelected(value.find(({ id }) => id === initialDocument));
      } },
      (error: unknown) => { if (!controller.signal.aborted) setLoadError(error); },
    );
    return () => controller.abort();
  }, [attempt, initialDocument]);
  useEffect(() => () => operation.current?.abort(), []);

  useEffect(() => {
    if (!pending || activity || loadError) return;
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    function schedule() {
      timer = setTimeout(() => {
        void studyApi.list(controller.signal).then((value) => {
          if (controller.signal.aborted || operation.current) return;
          setDocuments(value);
          setSelected((current) => value.find(({ id }) => id === current?.id));
          schedule();
        }, (error: unknown) => {
          if (!controller.signal.aborted && !operation.current) setLoadError(error);
        });
      }, 1000);
    }
    schedule();
    return () => { controller.abort(); clearTimeout(timer); };
  }, [pending, activity, loadError]);

  async function mutate(action: "upload" | "delete", execute: (signal: AbortSignal) => Promise<void>) {
    if (operation.current) return;
    const controller = new AbortController();
    operation.current = controller;
    setActionError(undefined);
    setNotice("");
    setActivity(action);
    try {
      await execute(controller.signal);
    } catch (error) {
      if (!controller.signal.aborted) {
        setActionError(error);
        if (action === "upload" && error instanceof StudyRequestError && error.status === 429) {
          restoreUploadFocus.current = true;
          if (error.retrySeconds) {
            setActionError(undefined);
            setCooldown(error.retrySeconds);
          }
        }
      }
    } finally {
      operation.current = null;
      if (!controller.signal.aborted) setActivity(undefined);
    }
  }

  function upload(event: FormEvent) {
    event.preventDefault();
    if (cooldown) return;
    const file = input.current?.files?.[0];
    const media = file && studyMedia(file.name);
    if (!file || !media || file.size === 0 || file.size > studyUploadLimit) {
      setActionError(new StudyRequestError(422, "Choose a nonempty .txt, .pdf, .docx or .pptx up to 2 MiB. Use a simple filename with letters, numbers or spaces."));
      input.current?.focus();
      return;
    }
    void mutate("upload", async (signal) => {
      if (uploadCommand.current?.file !== file) {
        uploadCommand.current = { file, key: crypto.randomUUID() };
      }
      const document = await studyApi.upload(file, media, uploadCommand.current.key, signal);
      if (signal.aborted) return;
      const duplicate = documents?.some(({ id }) => id === document.id);
      setDocuments((current) => current?.some(({ id }) => id === document.id) ? current : [document, ...(current ?? [])]);
      setSourcePage(1);
      filter("");
      if (!duplicate) setSelected(document);
      uploadCommand.current = undefined;
      setNotice(duplicate ? "This document is already in your library." : "Document accepted.");
      if (input.current) input.current.value = "";
    });
  }

  function remove() {
    const document = removing;
    if (!document) return;
    dialog.current?.close();
    void mutate("delete", async (signal) => {
      await studyApi.remove(document.id, signal);
      if (signal.aborted) return;
      if (lastPage.current?.id === document.id) lastPage.current = null;
      setDocuments((current) => current?.filter(({ id }) => id !== document.id));
      setSelected((current) => current?.id === document.id ? undefined : current);
      if (selected?.id === document.id) window.history.replaceState(null, "", "/study");
      setNotice("Document deleted.");
      focusAfterDelete.current = true;
    });
  }

  return <>
    <header><h1 className="text-4xl font-bold tracking-tight">Study materials</h1>
      <p className="mt-2 text-muted-foreground">Upload a document to read its extracted text in your private library.</p>
    </header>
    <div className={selected?.status === "ready" ? "study-split reading" : "study-split"}>
    <div className="study-shelf grid min-w-0 content-start gap-4">
    <form className="surface grid justify-items-start gap-3 p-5" onSubmit={upload}>
      <label htmlFor="study-file" className="font-semibold">Study document</label>
      <input ref={input} id="study-file" className="field w-full min-w-0 max-w-full" type="file" accept=".txt,.pdf,.docx,.pptx"
        aria-required="true" aria-invalid={actionError instanceof StudyRequestError && actionError.status === 422} aria-describedby={actionError ? "study-limits study-error" : "study-limits"} disabled={Boolean(activity)} />
      <p id="study-limits" className="text-sm text-muted-foreground">UTF-8 plain text, text-based PDF, DOCX or PPTX up to 2 MiB.</p>
      <button ref={retryUpload} className="action" aria-disabled={Boolean(cooldown)}
        disabled={Boolean(activity) || !documents}>Upload document</button>
      <p role="status">{activity === "upload" ? "Uploading document…" : activity === "delete" ? "Deleting document…" : notice}</p>
      {cooldown && <p role="alert">Please wait {cooldown} {cooldown === 1 ? "second" : "seconds"} before trying again.</p>}
      {actionError ? <div id="study-error"><Problem error={actionError} /></div> : null}
    </form>

    {!documents && !loadError && <LoadingPanel label="Loading study materials…" />}
    {loadError ? <section className="surface grid justify-items-start gap-3 p-5"><Problem error={loadError} />
      <button className="control" onClick={() => { setLoadError(undefined); retry(attempt + 1); }}>Retry library</button>
    </section> : null}

    {documents && <section className="surface grid gap-3 p-5 sm:p-7" aria-labelledby="library-title">
      <h2 id="library-title" className="text-xl font-bold">Your documents</h2>
      {documents.length > 0 && <label className="grid gap-2 text-sm">Search by file name
        <input className="field min-w-0" type="search" value={search} onChange={(e) => filter(e.target.value)} />
      </label>}
      {documents.length && !matches?.length ? <p role="status">No matching documents.</p> : null}
      {documents.length === 0 ? <p>No study documents yet.</p> : <ul className="divide-y divide-border">
        {matches?.map((document) => <li key={document.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
          <article className="min-w-0">
            <h3 className="break-words font-semibold">{document.name}</h3>
            <p className="text-sm text-muted-foreground">{document.media_type === "text/plain" ? "Plain text" : document.name.split(".").at(-1)?.toUpperCase()}
              {" / "}{Math.ceil(document.size_bytes / 1024)} KiB
              {document.status === "ready" && <>{" / "}{document.page_count} {document.page_count === 1 ? "page" : "pages"}</>}
            </p>
            <p role="status" className="text-sm font-medium">
              {({ queued: "Queued", processing: "Processing", ready: "Ready", failed: "Extraction failed" })[document.status]}
            </p>
            {document.status === "failed" && <p className="text-sm">Delete this file and upload a readable copy to try again.</p>}
            <time className="text-sm text-muted-foreground" dateTime={document.created_at}>{document.created_at.slice(0, 10)}</time>
          </article>
          <div className="flex flex-wrap gap-2">
            {document.status === "ready" && <button className="control" id={"preview-" + document.id} aria-current={selected?.id === document.id} aria-label={"Preview " + document.name} onClick={() => { setSourcePage(lastPage.current?.id === document.id ? lastPage.current.page : 1); setSelected(document); }}>Preview</button>}
            <button className="control" aria-label={"Delete " + document.name} disabled={Boolean(activity)} onClick={(event) => {
              trigger.current = event.currentTarget;
              setRemoving(document);
              dialog.current?.showModal();
            }}>Delete</button>
          </div>
        </li>)}
      </ul>}
    </section>}
    </div>
    {documents && initialDocument && !documents.some((item) => item.id === initialDocument) && <p role="status">The cited document is unavailable.</p>}
    {selected?.status === "ready" && <Preview key={selected.id + ":" + sourcePage} document={selected} initialPage={Math.min(sourcePage, selected.page_count)}
      back={() => {
        lastPage.current = { id: selected.id, page: Number(new URLSearchParams(location.search).get("page")) || 1 };
        setSelected(undefined);
        window.history.replaceState(null, "", "/study");
        requestAnimationFrame(() => (document.getElementById("preview-" + selected.id) ?? input.current)?.focus());
      }} />}
    </div>
    <dialog ref={dialog} aria-labelledby="delete-study-title"
      className="assessment-dialog surface m-auto w-[calc(100%-2rem)] max-w-md p-6 text-foreground"
      onClose={() => {
        // A queued close event can arrive after the next confirmation opens.
        if (dialog.current?.open) return;
        const previous = trigger.current;
        trigger.current = null;
        setRemoving(undefined);
        if (previous?.isConnected) previous.focus();
      }}>
      <h2 id="delete-study-title" className="text-xl font-bold">Delete study document?</h2>
      <p className="my-4 break-words">Remove {removing?.name} and its extracted text permanently. This cancels dependent generation and withdraws linked material. Your own note text stays.</p>
      <div className="flex flex-wrap gap-2">
        <button className="control" onClick={() => dialog.current?.close()}>Keep document</button>
        <button className="action" onClick={remove}>Delete document</button>
      </div>
    </dialog>
  </>;
}
