import { withdrawn } from "./withdrawal";
import type { components } from "@/types/api.generated";

export type StudyDocument = components["schemas"]["StudyDocumentView"];
type StudyPage = components["schemas"]["StudyPage"];

const path = "/api/classroom/study/documents";

export class StudyRequestError extends Error {
  constructor(readonly status: number, message: string, readonly retrySeconds?: number) {
    super(message);
  }
}

export async function studyRequest<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, { ...init, cache: "no-store", credentials: "same-origin" });
  if (response.status === 204) return undefined as T;
  const value = await response.json().catch(() => null);
  if (!response.ok || value === null) {
    if (response.status === 429) {
      const hint = response.headers.get("retry-after");
      const seconds = hint && /^[1-9]\d{0,3}$/.test(hint) ? Number(hint) : undefined;
      throw new StudyRequestError(429, seconds
        ? `Please wait ${seconds} ${seconds === 1 ? "second" : "seconds"} before trying again.`
        : "Too many requests. Please try again later.", seconds);
    }
    throw new StudyRequestError(response.status, value?.message ?? "The study service is unavailable.");
  }
  return value as T;
}

export const studyApi = {
  list: (signal: AbortSignal) => studyRequest<StudyDocument[]>(path, { signal }),
  upload: (file: File, type: string, command: string, signal: AbortSignal) => studyRequest<StudyDocument>(path, {
    method: "POST", body: file, signal,
    headers: { "Content-Type": type, "X-Document-Name": file.name, "Idempotency-Key": command },
  }),
  page: (id: string, number: number, signal: AbortSignal) =>
    studyRequest<StudyPage>(path + "/" + encodeURIComponent(id) + "/pages/" + number, { signal }),
  remove: async (id: string, signal: AbortSignal) => {
    await studyRequest<void>(path + "/" + encodeURIComponent(id), { method: "DELETE", signal });
    withdrawn(id);
  },
};