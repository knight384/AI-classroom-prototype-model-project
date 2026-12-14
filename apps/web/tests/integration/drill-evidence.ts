import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import type { Page, Request, TestInfo } from "@playwright/test";

// Persist only fixed classifications and numbers. Never serialize arbitrary page data.
const routes = new Set(["login", "flashcards", "exams", "account", "cards", "review-queue",
  "revision", "exam-goals", "decks", "edit", "review", "checklist", "plan", "topics"]);

function route(url: string) {
  const path = new URL(url).pathname;
  const last = path.split("/").at(-1) ?? "";
  return routes.has(last) ? last : "other";
}

export function observeDrill(page: Page, info: TestInfo, folder: string) {
  const start = Date.now();
  const events: { route: string; method: string; ms: number; status: number | null; elapsed?: number }[] = [];
  const pending = new WeakMap<Request, (typeof events)[number]>();
  page.on("request", (request) => {
    if (!new URL(request.url()).pathname.startsWith("/api/classroom/")) return;
    const event = { route: route(request.url()), method: request.method(), ms: Date.now() - start, status: null };
    pending.set(request, event);
    events.push(event);
    if (events.length > 48) events.shift();
  });
  page.on("response", (response) => {
    const event = pending.get(response.request());
    if (event) {
      event.status = response.status();
      event.elapsed = Date.now() - start - event.ms;
    }
  });
  page.on("requestfailed", (request) => {
    const event = pending.get(request);
    if (event) event.status = 0;
  });
  return async () => {
    if (info.status === "passed") return;
    const state = await page.evaluate(() => ({
      alert: !!document.querySelector('[role="alert"]'),
      busy: !!document.querySelector('[aria-busy="true"]'),
      reviewError: document.body.innerText.includes("Could not load the review queue."),
      reviewButton: document.body.innerText.includes("Start spaced review"),
      saved: document.body.innerText.includes("Goal saved."),
      rejected: document.body.innerText.includes("Could not save the goal."),
      legacyIndiaZone: Intl.DateTimeFormat().resolvedOptions().timeZone === "Asia/Calcutta",
    })).catch(() => null);
    const message = info.error?.message ?? "";
    const assertion = message.includes("Start spaced review") ? "start-review"
      : message.includes("Goal saved.") ? "goal-ack" : "other";
    const report = { index: info.testId, line: info.line, status: info.status, assertion,
      route: route(page.url()), elapsed: Date.now() - start, events, state };
    mkdirSync(folder, { recursive: true });
    writeFileSync(join(folder, info.testId + ".json"), JSON.stringify(report, null, 2));
  };
}
