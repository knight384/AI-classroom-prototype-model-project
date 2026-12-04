import { expect, test, type Page } from "@playwright/test";

const history = "**/api/classroom/lessons?*";
const memory = /\/api\/classroom\/me\/memory(?:[/?]|$)/;
const first = "a5237495-32ca-45aa-93ac-4ffd301e9050";
const second = "a5237495-32ca-45aa-93ac-4ffd301e9051";
const observed = "2026-11-30T10:00:00Z";

async function signIn(page: Page) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
}

async function capture(page: Page, name: string) {
  const folder = process.env.PROGRESS_SCREENSHOTS;
  if (folder) await page.screenshot({ path: folder + "/" + name + ".png", fullPage: true });
}

test("learning history loads owned pages and bounds progress counts to shown records", async ({ page }) => {
  let nextReads = 0;
  await page.route(history, async (route) => {
    const next = new URL(route.request().url()).searchParams.get("cursor");
    if (next && ++nextReads === 1) return route.fulfill({ status: 503, json: { code: "gateway_unavailable" } });
    await route.fulfill({ json: next ? { items: [
      { lesson_id: second, topic_id: "electric-power", status: "completed", created_at: observed },
    ], next_cursor: null } : { items: [
      { lesson_id: first, topic_id: "ohms-law", status: "completed", created_at: observed },
    ], next_cursor: "history-page" } });
  });
  await signIn(page);
  await page.goto("/dashboard");
  await page.getByRole("navigation", { name: "Workspace", exact: true }).getByRole("link", { name: "History" }).click();
  await expect(page.getByText("Counts cover the lessons loaded below.")).toBeVisible();
  await page.getByRole("button", { name: "Load more lessons" }).click();
  await expect(page.getByRole("region", { name: "Lessons" }).getByRole("alert")).toBeVisible();
  await expect(page.getByRole("link", { name: "View lesson" })).toHaveCount(1);
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByRole("link", { name: "View lesson" })).toHaveCount(2);
  await expect(page.getByRole("link", { name: "View lesson" }).last()).toHaveAttribute("href", "/classroom/" + second);
  await expect(page.getByText("Completed lessons").locator("..").locator("dd")).toHaveText("2");
  await capture(page, "learning-history");
});

test("memory confirmation, uncertain write and cleanup hide observations and reuse the key", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  let cleared = false;
  let checks = 0;
  const keys: string[] = [];
  await page.route(memory, async (route) => {
    const request = route.request();
    const { pathname } = new URL(request.url());
    if (request.method() === "DELETE") {
      keys.push(request.headers()["idempotency-key"]);
      cleared = true;
      if (keys.length === 1) return route.fulfill({ status: 503, json: { code: "gateway_unavailable" } });
      return route.fulfill({ status: 202, json: { operation_id: first, status: "pending", poll_after_seconds: 1 } });
    }
    if (pathname.includes("/operations/")) {
      return route.fulfill({ json: { operation_id: first, status: ++checks === 1 ? "pending" : "complete" } });
    }
    return route.fulfill({ json: { next_cursor: null, items: cleared ? [] : [
      { concept_id: "electric-power", status: "unresolved", observed_at: observed, resolved_at: null, tentative_note: "<script>inert_memory_fixture()</script>" },
    ] } });
  });
  await signIn(page);
  await page.goto("/memory");
  await expect(page.getByText("<script>inert_memory_fixture()</script>", { exact: true })).toBeVisible();
  await expect(page.locator("script").filter({ hasText: /^inert_memory_fixture\(\)$/ })).toHaveCount(0);
  await capture(page, "learning-memory");
  await page.getByRole("button", { name: "Clear learning memory" }).click();
  await expect(page.getByRole("dialog", { name: "Clear learning memory?" })).toBeVisible();
  await capture(page, "clear-memory-confirmation");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Clear learning memory" })).toBeFocused();
  expect(keys).toHaveLength(0);
  await page.getByRole("button", { name: "Clear learning memory" }).click();
  await page.getByRole("button", { name: "Clear memory", exact: true }).click();
  await expect(page.getByText(/The request was not confirmed/)).toBeVisible();
  await expect(page.getByText("Possible misconception", { exact: true })).toHaveCount(0);
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByText("Memory clearing and checkpoint cleanup are complete.")).toBeVisible();
  await expect(page.getByText("No saved observations.")).toBeVisible();
  expect(keys).toHaveLength(2);
  expect(keys[0]).toBeTruthy();
  expect(keys[1]).toBe(keys[0]);
  expect(checks).toBe(2);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await capture(page, "memory-cleanup-complete");
});

test("history and memory require verified workspace sign-in", async ({ page }) => {
  for (const path of ["/history", "/memory"]) {
    await page.goto(path);
    await expect(page).toHaveURL(/\/auth\/login$/);
  }
});