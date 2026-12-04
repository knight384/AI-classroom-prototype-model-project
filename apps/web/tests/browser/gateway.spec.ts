import { expect, test } from "@playwright/test";

import { ClassroomApiError, pollClassroom } from "../../src/lib/classroom-api";

test("gateway requires a session and rejects unlisted paths and origins", async ({ request }) => {
  const signedOut = await request.get("/api/classroom/topics");
  expect(signedOut.status()).toBe(401);
  expect(signedOut.headers()["cache-control"]).toBe("private, no-store");
  expect((await signedOut.json()).code).toBe("unauthenticated");
  expect((await request.get("/api/classroom/health")).status()).toBe(404);
  const foreign = await request.post("/api/classroom/lessons", {
    headers: { Origin: "https://elsewhere.invalid", "Idempotency-Key": "browser-test" },
    data: { topic_id: "ohms-law" },
  });
  expect(foreign.status()).toBe(403);
  expect((await foreign.json()).code).toBe("invalid_origin");
});

test("gateway forwards a verified bearer and translates polling headers", async ({ page }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
  const response = await page.evaluate(async () => {
    const topics = await fetch("/api/classroom/topics");
    const create = await fetch("/api/classroom/lessons", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Idempotency-Key": "browser-create" },
      body: JSON.stringify({ topic_id: "ohms-law" }),
    });
    return {
      topics: await topics.json(), topicStatus: topics.status, status: create.status,
      location: create.headers.get("location"), retry: create.headers.get("retry-after"),
    };
  });
  expect(response.topicStatus).toBe(200);
  expect(response.topics[0].id).toBe("ohms-law");
  expect(response.status).toBe(202);
  expect(response.location).toMatch(/^\/api\/classroom\/lessons\/[\da-f-]+$/);
  expect(response.retry).toBe("2");
  expect((await page.request.get("/api/classroom/topics?unsupported=1")).status()).toBe(422);
});

test("poller uses Retry-After and stops immediately on cancellation", async () => {
  let calls = 0;
  const started = Date.now();
  const result = await pollClassroom(async () => {
    if (++calls === 1) throw new ClassroomApiError(429, "rate_limited", undefined, 2);
    return "completed";
  }, () => false, new AbortController().signal);
  expect(result).toBe("completed");
  expect(Date.now() - started).toBeGreaterThanOrEqual(1900);
  const cancel = new AbortController();
  const pending = pollClassroom(async () => {
    cancel.abort(new Error("synthetic cancellation"));
    return "queued";
  }, () => true, cancel.signal);
  await expect(pending).rejects.toThrow("synthetic cancellation");
});
