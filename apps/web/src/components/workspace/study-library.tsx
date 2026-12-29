"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";

import { LoadingPanel } from "@/components/workspace/states";
import { studyApi, StudyRequestError, type StudyDocument } from "@/lib/study-api";
import { studyMedia, studyUploadLimit } from "@/lib/study-files";

function Problem({ error }: { error: unknown }) {
  if (error instanceof StudyRequestError && error.status === 401) {
    return <p role="alert">Your session has expired. <Link className="underline" href="/auth/login">Sign in</Link></p>;
  }
  return <p role="alert">{error instanceof StudyRequestError ? error.message : "The request did not finish. Try again."}</p>;
}

function Preview({ document, initialPage }: { document: StudyDocument; initialPage: number }) {
  const [page, setPage] = useState(initialPage);
  const [attempt, retry] = useState(0);
  const [result, setResult] = useState<{ page: number; attempt: number; text?: string; error?: unknown }>();
  useEffect(() => {
    const controller = new AbortController();
    void studyApi.page(document.id, page, controller.signal).then(
      ({ text }) => { if (!controller.signal.aborted) setResult({ page, attempt, text }); },
      (error: unknown) => { if (!controller.signal.aborted) setResult({ page, attempt, error }); },
    );
    return () => controller.abort();
  }, [document.id, page, attempt]);
  const current = result?.page === page && result.attempt === attempt ? result : undefined;
  return <section className="surface grid min-w-0 gap-4 p-5 sm:p-7" aria-labelledby="preview-title">
    <h2 id="preview-title" className="break-words text-xl font-bold">Extracted text · {document.name}</h2>
    <nav className="flex flex-wrap items-center gap-2" aria-label="Document pages">
      <button className="control" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous page</button>
      <p role="status">Page {page} of {document.page_count}</p>
      <button className="control" disabled={page === document.page_count} onClick={() => setPage(page + 1)}>Next page</button>
    </nav>
    {!current ? <LoadingPanel label="Loading extracted text…" /> : current.error ?
      <><Problem error={current.error} /><button className="control justify-self-start" onClick={() => retry(attempt + 1)}>Retry preview</button></> :
      <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">{current.text || "This page has no extracted text."}</p>}
  </section>;
}

export function StudyLibrary({ initialDocument, initialPage = 1 }: { initialDocument?: string; initialPage?: number }) {
  const [documents, setDocuments] = useState<StudyDocument[]>();
  const [attempt, retry] = useState(0);
  const [loadError, setLoadError] = useState<unknown>();
  const [actionError, setActionError] = useState<unknown>();
  const [selected, setSelected] = useState<StudyDocument>();
  const [sourcePage, setSourcePage] = useState(initialPage);
  const [removing, setRemoving] = useState<StudyDocument>();
  const [activity, setActivity] = useState<"upload" | "delete">();
  const [notice, setNotice] = useState("");
  const uploadCommand = useRef<{ file: File; key: string } | undefined>(undefined);
  const pending = Boolean(documents?.some(({ status }) => status === "queued" || status === "processing"));
  const input = useRef<HTMLInputElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const operation = useRef<AbortController | null>(null);
  const trigger = useRef<HTMLButtonElement | null>(null);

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
      if (!controller.signal.aborted) setActionError(error);
    } finally {
      operation.current = null;
      if (!controller.signal.aborted) setActivity(undefined);
    }
  }

  function upload(event: FormEvent) {
    event.preventDefault();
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
      setSelected(document);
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
      setDocuments((current) => current?.filter(({ id }) => id !== document.id));
      setSelected((current) => current?.id === document.id ? undefined : current);
      setNotice("Document deleted.");
      input.current?.focus();
    });
  }

  return <>
    <header><h1 className="text-4xl font-bold tracking-tight">Study materials</h1>
      <p className="mt-2 text-muted-foreground">Upload a document to read its extracted text in your private library.</p>
    </header>
    <form className="surface grid justify-items-start gap-4 p-5 sm:p-7" onSubmit={upload}>
      <label htmlFor="study-file" className="font-semibold">Study document</label>
      <input ref={input} id="study-file" className="field w-full max-w-md" type="file" accept=".txt,.pdf,.docx,.pptx"
        required aria-describedby={actionError ? "study-limits study-error" : "study-limits"} disabled={Boolean(activity)} />
      <p id="study-limits" className="text-sm text-muted-foreground">UTF-8 plain text, text-based PDF, DOCX or PPTX up to 2 MiB.</p>
      <button className="action" disabled={Boolean(activity) || !documents}>Upload document</button>
      <p role="status">{activity === "upload" ? "Uploading document…" : activity === "delete" ? "Deleting document…" : notice}</p>
      {actionError ? <div id="study-error"><Problem error={actionError} /></div> : null}
    </form>
    {!documents && !loadError && <LoadingPanel label="Loading study materials…" />}
    {loadError ? <section className="surface grid justify-items-start gap-3 p-5"><Problem error={loadError} />
      <button className="control" onClick={() => { setLoadError(undefined); retry(attempt + 1); }}>Retry library</button>
    </section> : null}
    {documents && <section className="surface grid gap-3 p-5 sm:p-7" aria-labelledby="library-title">
      <h2 id="library-title" className="text-xl font-bold">Your documents</h2>
      {documents.length === 0 ? <p>No study documents yet.</p> : <ul className="divide-y divide-border">
        {documents.map((document) => <li key={document.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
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
            {document.status === "ready" && <button className="control" aria-label={"Preview " + document.name} onClick={() => { setSourcePage(1); setSelected(document); }}>Preview</button>}
            <button className="control" aria-label={"Delete " + document.name} disabled={Boolean(activity)} onClick={(event) => {
              trigger.current = event.currentTarget;
              setRemoving(document);
              dialog.current?.showModal();
            }}>Delete</button>
          </div>
        </li>)}
      </ul>}
    </section>}
    {documents && initialDocument && !selected && <p role="status">The cited document is unavailable.</p>}
    {selected?.status === "ready" && <Preview key={selected.id + ":" + sourcePage} document={selected} initialPage={Math.min(sourcePage, selected.page_count)} />}
    <dialog ref={dialog} aria-labelledby="delete-study-title"
      className="assessment-dialog surface m-auto w-[calc(100%-2rem)] max-w-md p-6 text-foreground"
      onClose={() => trigger.current?.focus()}>
      <h2 id="delete-study-title" className="text-xl font-bold">Delete study document?</h2>
      <p className="my-4 break-words">Remove {removing?.name} and its extracted text from your library.</p>
      <div className="flex flex-wrap gap-2">
        <button className="control" onClick={() => dialog.current?.close()}>Keep document</button>
        <button className="action" onClick={remove}>Delete document</button>
      </div>
    </dialog>
  </>;
}
