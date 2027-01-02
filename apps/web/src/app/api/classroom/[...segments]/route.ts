import { type NextRequest } from "next/server";

import { authServer } from "@/lib/auth-server";
import { isSameOrigin } from "@/lib/auth-policy";
import { studyMedia, studyUploadLimit } from "@/lib/study-files";

const ID = "[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}";
const ownedLesson = new RegExp("^lessons/" + ID + "$");
const lessonCommand = new RegExp("^lessons/" + ID + "/(submission|retry)$");
const cleanupStatus = new RegExp("^me/memory/operations/" + ID + "$");
const visualJobs = "study/visual-jobs";
const visualJob = new RegExp("^" + visualJobs + "/" + ID + "$");
const savedVisuals = "study/saved-visuals";
const savedVisual = new RegExp("^" + savedVisuals + "/" + ID + "$");
const studyCollection = "study/documents";
const studyDocument = new RegExp("^" + studyCollection + "/" + ID + "$");
const studyPage = new RegExp("^" + studyCollection + "/" + ID + "/pages/(?:[1-9]|[12][0-9]|3[012])$");
const tutorCollection = "study/conversations";
const tutorConversation = new RegExp("^" + tutorCollection + "/" + ID + "$");
const tutorTitle = new RegExp("^" + tutorCollection + "/" + ID + "/title$");
const tutorJobs = new RegExp("^" + tutorCollection + "/" + ID + "/turn-jobs$");
const tutorJob = new RegExp("^" + tutorCollection + "/" + ID + "/turn-jobs/" + ID + "$");
const tutorTurn = new RegExp("^" + tutorCollection + "/" + ID + "/turns$");
const decks = "study/decks";
const deck = new RegExp("^" + decks + "/" + ID + "$");
const deckCards = new RegExp("^" + decks + "/" + ID + "/cards$");
const cardCommand = new RegExp("^" + decks + "/" + ID + "/cards/" + ID + "/(edit|remove|review)$");
const revision = decks + "/revision";
const reviewQueue = new RegExp("^" + decks + "/" + ID + "/review-queue$");
const cardJobs = new RegExp("^" + decks + "/" + ID + "/card-jobs$");
const cardDraftDecision = new RegExp("^" + decks + "/" + ID + "/card-jobs/" + ID + "/drafts/[0-5]/(accept|reject)$");
const deckTitle = new RegExp("^" + decks + "/" + ID + "/title$");
const mockExams = "study/mock-exams";
const mockAttempt = new RegExp("^" + mockExams + "/" + ID + "$");
const mockCommand = new RegExp("^" + mockExams + "/" + ID + "/(answers|submit)$");
const examGoals = "study/exam-goals";
const examPlan = new RegExp("^" + examGoals + "/" + ID + "/plan$");
const checklist = new RegExp("^" + examGoals + "/" + ID + "/checklist$");
const checklistChange = new RegExp("^" + examGoals + "/" + ID + "/checklist/(reschedule|" + ID + "/(complete|move))$");
const examGoalCommand = new RegExp("^" + examGoals + "/" + ID + "/(edit|remove)$");
const notesCollection = "study/notes";
const noteJobs = notesCollection + "/generation-jobs";
const noteJob = new RegExp("^" + noteJobs + "/" + ID + "$");
const noteResource = new RegExp("^" + notesCollection + "/" + ID + "$");
const noteExport = new RegExp("^" + notesCollection + "/" + ID + "/export$");
const cache = { "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff" };

function resultError(status: number, code: string, message: string) {
  return Response.json({ code, message, request_id: crypto.randomUUID() }, { status, headers: cache });
}

async function bounded(stream: ReadableStream<Uint8Array> | null, max: number, signal: AbortSignal) {
  signal.throwIfAborted();
  const reader = stream?.getReader();
  const buffer = new Uint8Array(max);
  let length = 0;
  if (!reader) return buffer.subarray(0, 0);
  const cancel = () => { void reader.cancel().catch(() => undefined); };
  signal.addEventListener("abort", cancel, { once: true });
  try {
    for (;;) {
      const next = await reader.read();
      signal.throwIfAborted();
      if (next.done) return buffer.subarray(0, length);
      if (length + next.value.byteLength > max) {
        void reader.cancel().catch(() => undefined);
        throw new RangeError("Request or response exceeds the configured limit");
      }
      buffer.set(next.value, length);
      length += next.value.byteLength;
    }
  } finally {
    signal.removeEventListener("abort", cancel);
    reader.releaseLock();
  }
}

function apiOrigin() {
  try {
    const url = new URL(process.env.BACKEND_API_URL ?? "");
    if (url.href !== url.origin + "/") return null;
    if (url.protocol === "https:") return url.origin;
    if (url.protocol === "http:" && ["localhost", "127.0.0.1"].includes(url.hostname)) return url.origin;
  } catch {
    return null;
  }
  return null;
}

async function handle(request: NextRequest, context: RouteContext<"/api/classroom/[...segments]">) {
  const { segments } = await context.params;
  if (!segments.every((segment) => /^[A-Za-z0-9-]{1,70}$/.test(segment))) {
    return resultError(404, "not_found", "Resource not found.");
  }
  const path = segments.join("/");
  const method = request.method;
  const upload = method === "POST" && path === studyCollection;
  const resourceDelete = method === "DELETE" && (studyDocument.test(path) || tutorConversation.test(path) || noteResource.test(path) || noteJob.test(path) || savedVisual.test(path) || deck.test(path));
  const allowed = method === "GET"
    ? ["topics", "lessons", "me/memory", "me/preferences"].includes(path) || ownedLesson.test(path) || cleanupStatus.test(path) || path === studyCollection || studyPage.test(path) || path === tutorCollection || tutorConversation.test(path) || tutorJobs.test(path) || tutorJob.test(path) || path === notesCollection || noteResource.test(path) || noteExport.test(path) || path === noteJobs || noteJob.test(path) || path === visualJobs || visualJob.test(path) || path === savedVisuals || savedVisual.test(path) || path === decks || deckCards.test(path) || reviewQueue.test(path) || path === revision || path === examGoals || path === mockExams + "/timing" || mockAttempt.test(path) || path === mockExams || examPlan.test(path) || checklist.test(path) || cardJobs.test(path) || /^study\/visuals\/(electric-circuits|ohms-law|electric-power)$/.test(path)
    : method === "POST"
      ? path === "me/preferences" || path === "lessons" || lessonCommand.test(path) || upload || path === tutorCollection || tutorTitle.test(path) || tutorTurn.test(path) || tutorJobs.test(path) || path === notesCollection || path === noteJobs || noteResource.test(path) || path === savedVisuals || path === visualJobs || path === decks || deckTitle.test(path) || deckCards.test(path) || cardCommand.test(path) || cardJobs.test(path) || cardDraftDecision.test(path) || path === examGoals || path === mockExams || mockCommand.test(path) || examGoalCommand.test(path) || checklist.test(path) || checklistChange.test(path)
      : resourceDelete || (method === "DELETE" && path === "me/memory");
  if (!allowed) return resultError(404, "not_found", "Resource not found.");

  const origin = apiOrigin();
  const auth = await authServer();
  if (!origin || !auth) return resultError(503, "gateway_unavailable", "Authentication or API configuration is required.");
  if (method !== "GET" && !isSameOrigin(request.headers.get("origin"), auth.config.origin)) {
    return resultError(403, "invalid_origin", "This request could not be verified.");
  }
  const url = new URL("/v1/" + path, origin);
  for (const [key, value] of request.nextUrl.searchParams) {
    const pageable = method === "GET" && ["lessons", "me/memory"].includes(path);
    const validPage = pageable && ["limit", "cursor"].includes(key) && value.length <= 512;
    const validZone = method === "GET" && (reviewQueue.test(path) || path === revision) && key === "timezone"
      && /^[A-Za-z0-9_+/-]{1,80}$/.test(value);
    if ((!validPage && !validZone) || url.searchParams.has(key)) {
      return resultError(422, "invalid_request", "Invalid query parameters.");
    }
    url.searchParams.set(key, value);
  }

  const deadline = AbortSignal.any([request.signal, AbortSignal.timeout(upload || tutorTurn.test(path) || path === notesCollection && method === "POST" ? 30_000 : 8000)]);
  try {
    const { data: identity, error } = await auth.identity();
    if (error && (error.status === 429 || (error.status ?? 0) >= 500 || error.name === "AuthRetryableFetchError")) {
      return resultError(503, "verification_unavailable", "Session verification is temporarily unavailable.");
    }
    if (!identity?.claims.sub) return resultError(401, "unauthenticated", "Sign in to continue.");
    const { data: session } = await auth.client.auth.getSession();
    if (!session.session?.access_token) return resultError(401, "unauthenticated", "Sign in to continue.");
    const headers = new Headers({ Authorization: "Bearer " + session.session.access_token, Accept: "application/json" });
    if (path === "me/preferences") {
      const scope = request.headers.get("x-preference-scope");
      if (!scope || !/^[a-f0-9]{64}$/.test(scope)) return resultError(403, "session_changed", "Reload your account.");
      headers.set("X-Preference-Scope", scope);
    }
    let body: Uint8Array<ArrayBuffer> | undefined;
    if (upload) {
      const name = request.headers.get("x-document-name") ?? "";
      const media = studyMedia(name);
      if (!media || request.headers.get("content-type") !== media) {
        return resultError(415, "unsupported_media", "Choose a .txt, .pdf, .docx or .pptx with a supported filename.");
      }
      try {
        body = await bounded(request.body, studyUploadLimit, deadline);
      } catch (error) {
        if (error instanceof RangeError) return resultError(413, "document_too_large", "The maximum upload is 2 MiB.");
        throw error;
      }
      headers.set("Content-Type", media);
      headers.set("X-Document-Name", name);
      const key = request.headers.get("idempotency-key");
      if (!key || !/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(key)) {
        return resultError(422, "invalid_request", "An upload idempotency key is required.");
      }
      headers.set("Idempotency-Key", key);
    } else if (method !== "GET" && !resourceDelete) {
      const key = request.headers.get("idempotency-key");
      if (!key || !/^[A-Za-z0-9_.:-]{1,128}$/.test(key)) {
        return resultError(422, "invalid_request", "A valid idempotency key is required.");
      }
      headers.set("Idempotency-Key", key);
      if (method === "POST" && !path.endsWith("/retry")) {
        if (!/^application\/json(?:;|$)/i.test(request.headers.get("content-type") ?? "")) {
          return resultError(422, "invalid_request", "Expected a JSON request.");
        }
        try {
          body = await bounded(request.body, 16384, deadline);
        } catch (error) {
          if (error instanceof RangeError) return resultError(413, "request_too_large", "Request is too large.");
          throw error;
        }
        headers.set("Content-Type", "application/json");
      }
    }
    const upstream = await fetch(url, { method, headers, body, cache: "no-store", redirect: "error", signal: deadline });
    if ((resourceDelete || (method === "POST" && (((cardCommand.test(path) || examGoalCommand.test(path)) && path.endsWith("/remove")) || (cardDraftDecision.test(path) && path.endsWith("/reject"))))) && upstream.status === 204) return new Response(null, { status: 204, headers: cache });
    if (!/^application\/json(?:;|$)/i.test(upstream.headers.get("content-type") ?? "")) {
      return resultError(503, "gateway_unavailable", "The classroom API response is unavailable.");
    }
    const content = await bounded(upstream.body, cardJobs.test(path) ? 2_097_152 : tutorConversation.test(path) || tutorTurn.test(path) || deckCards.test(path) || reviewQueue.test(path) ? 1_048_576 : 524288, deadline);
    const reply = new Headers({ ...cache, "Content-Type": "application/json" });
    const retryAfter = upstream.headers.get("retry-after");
    if (retryAfter && /^[1-9]\d{0,3}$/.test(retryAfter)) reply.set("Retry-After", retryAfter);
    const requestId = upstream.headers.get("x-request-id");
    if (requestId && /^[A-Za-z0-9-]{1,64}$/.test(requestId)) reply.set("X-Request-ID", requestId);
    const location = upstream.headers.get("location");
    if (location?.startsWith("/v1/") && (ownedLesson.test(location.slice(4)) || cleanupStatus.test(location.slice(4)))) {
      reply.set("Location", "/api/classroom/" + location.slice(4));
    }
    return new Response(content, { status: upstream.status, headers: reply });
  } catch {
    return resultError(503, "gateway_unavailable", "The classroom API is temporarily unavailable.");
  }
}

export const GET = handle;
export const POST = handle;
export const DELETE = handle;
