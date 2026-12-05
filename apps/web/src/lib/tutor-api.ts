import { studyRequest } from "@/lib/study-api";
import type { components } from "@/types/api.generated";

type Schema = components["schemas"];
export type Conversation = Schema["ConversationSummary"];
export type Transcript = Schema["ConversationDetail"];
export type TutorQuestion = Schema["TutorQuestion"];

const base = "/api/classroom/study/conversations";
const conversation = (id: string) => base + "/" + encodeURIComponent(id);

function post<T>(path: string, data: object, signal: AbortSignal, key: string = crypto.randomUUID()) {
  return studyRequest<T>(path, { method: "POST", body: JSON.stringify(data), signal,
    headers: { "Content-Type": "application/json", "Idempotency-Key": key } });
}

export const tutorApi = {
  list: (signal: AbortSignal) => studyRequest<Conversation[]>(base, { signal }),
  create: (title: string, signal: AbortSignal) => post<Conversation>(base, { title }, signal),
  read: (id: string, signal: AbortSignal) => studyRequest<Transcript>(conversation(id), { signal }),
  rename: (id: string, title: string, signal: AbortSignal) =>
    post<Conversation>(conversation(id) + "/title", { title }, signal),
  ask: (id: string, question: TutorQuestion, key: string, signal: AbortSignal) =>
    post<Transcript>(conversation(id) + "/turns", question, signal, key),
  remove: (id: string, signal: AbortSignal) =>
    studyRequest<void>(conversation(id), { method: "DELETE", signal }),
};