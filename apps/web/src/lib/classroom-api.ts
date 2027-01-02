import type { components, paths } from "@/types/api.generated";

type Schema = components["schemas"];
type History = paths["/v1/lessons"]["get"]["responses"][200]["content"]["application/json"];
type Memory = paths["/v1/me/memory"]["get"]["responses"][200]["content"]["application/json"];
type Query = { limit?: number; cursor?: string };
const prefix = "/api/classroom/";

export class ClassroomApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    readonly requestId?: string,
    readonly retryAfterSeconds?: number,
  ) {
    super("Classroom request failed.");
  }
}

function query(path: string, page: Query) {
  const params = new URLSearchParams();
  if (page.limit !== undefined) params.set("limit", String(page.limit));
  if (page.cursor) params.set("cursor", page.cursor);
  return params.size ? path + "?" + params.toString() : path;
}

async function request<T>(
  path: string, signal?: AbortSignal, method = "GET", key?: string, body?: object,
  responseHint?: (headers: Headers) => void,
): Promise<T> {
  const headers = new Headers({ Accept: "application/json" });
  if (key) headers.set("Idempotency-Key", key);
  if (body) headers.set("Content-Type", "application/json");
  let response: Response;
  try {
    response = await fetch(prefix + path, {
      method, headers, signal, cache: "no-store", credentials: "same-origin",
      body: body && JSON.stringify(body),
    });
  } catch {
    signal?.throwIfAborted();
    throw new ClassroomApiError(503, "network_unavailable");
  }
  const value: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = value && typeof value === "object" ? value as Record<string, unknown> : {};
    const retry = response.headers.get("retry-after");
    throw new ClassroomApiError(
      response.status,
      typeof error.code === "string" && /^[a-z_]{1,64}$/.test(error.code) ? error.code : "request_failed",
      typeof error.request_id === "string" ? error.request_id : undefined,
      retry && /^[1-9]\d{0,3}$/.test(retry) ? Number(retry) : undefined,
    );
  }
  if (!value || typeof value !== "object") throw new ClassroomApiError(503, "invalid_response");
  responseHint?.(response.headers);
  return value as T;
}

export const classroomApi = {
  topics: (signal?: AbortSignal) => request<Schema["TopicView"][]>("topics", signal),
  create: (body: Schema["CreateLesson"], key: string, signal?: AbortSignal) =>
    request<Schema["LessonAck"]>("lessons", signal, "POST", key, body),
  async lesson(id: string, signal?: AbortSignal) {
    let retryAfter: number | undefined;
    const lesson = await request<Schema["LessonDetail"]>(
      "lessons/" + encodeURIComponent(id), signal, "GET", undefined, undefined,
      (headers) => {
        const value = headers.get("retry-after");
        if (value && /^[1-9]\d{0,3}$/.test(value)) retryAfter = Number(value);
      },
    );
    return retryAfter === undefined ? lesson : {
      ...lesson, poll_after_seconds: Math.max(retryAfter, lesson.poll_after_seconds ?? 0),
    };
  },
  history: (page: Query = {}, signal?: AbortSignal) => request<History>(query("lessons", page), signal),
  submit: (id: string, body: Schema["SubmissionBody"], key: string, signal?: AbortSignal) =>
    request<Schema["SubmissionAck"]>("lessons/" + encodeURIComponent(id) + "/submission", signal, "POST", key, body),
  retry: (id: string, key: string, signal?: AbortSignal) =>
    request<Schema["LessonAck"]>("lessons/" + encodeURIComponent(id) + "/retry", signal, "POST", key),
  memory: (page: Query = {}, signal?: AbortSignal) => request<Memory>(query("me/memory", page), signal),
  clearMemory: (key: string, signal?: AbortSignal) => request<Schema["ClearAck"]>("me/memory", signal, "DELETE", key),
  cleanupStatus: (id: string, signal?: AbortSignal) => request<Schema["CleanupView"]>(
    "me/memory/operations/" + encodeURIComponent(id), signal,
  ),
};

function wait(ms: number, signal: AbortSignal) {
  return new Promise<void>((resolve, reject) => {
    if (signal.aborted) return reject(signal.reason);
    const cancel = () => { clearTimeout(timer); reject(signal.reason); };
    const timer = setTimeout(() => {
      signal.removeEventListener("abort", cancel);
      resolve();
    }, ms);
    signal.addEventListener("abort", cancel, { once: true });
  });
}

export async function pollClassroom<T>(
  get: (signal: AbortSignal) => Promise<T>,
  pending: (value: T) => boolean,
  signal: AbortSignal,
  notify?: (value: T) => void,
  suggestedDelay?: (value: T) => number | null | undefined,
  initialDelaySeconds?: number,
): Promise<T> {
  const deadline = AbortSignal.any([signal, AbortSignal.timeout(180000)]);
  if (initialDelaySeconds != null && Number.isFinite(initialDelaySeconds) && initialDelaySeconds > 0) {
    await wait(initialDelaySeconds * 1000, deadline);
  }
  for (let attempt = 0; attempt < 30; attempt++) {
    deadline.throwIfAborted();
    let delay = Math.min(10000, 1000 * 2 ** Math.min(attempt, 4));
    try {
      const value = await get(deadline);
      notify?.(value);
      if (!pending(value)) return value;
      const seconds = suggestedDelay?.(value);
      delay = seconds != null && Number.isFinite(seconds) && seconds >= 0
        ? Math.max(delay, seconds * 1000) : Math.max(delay, 2000);
    } catch (error) {
      if (!(error instanceof ClassroomApiError) || ![429, 503].includes(error.status)) throw error;
      delay = Math.max(delay, (error.retryAfterSeconds ?? 0) * 1000);
    }
    await wait(delay, deadline);
  }
  throw new ClassroomApiError(503, "poll_limit");
}
