import { expect, test, type Page } from "@playwright/test";

const endpoint = "**/api/classroom/lessons/*/submission";
const detail = "**/api/classroom/lessons/*";

async function start(page: Page) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
  await page.goto("/classroom");
  const created = page.waitForResponse((res) => res.request().method() === "POST" && res.url().endsWith("/api/classroom/lessons"));
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  expect((await created).status()).toBe(202);
  await expect(page).toHaveURL(/\/classroom\/[a-f0-9-]+$/);
  await expect(page.getByRole("heading", { name: "Practice assessment" })).toBeVisible();
}

async function answer(page: Page, picks: string[]) {
  for (let i = 0; i < picks.length; i++) {
    await page.getByRole("button", { name: new RegExp("^Question " + (i + 1) + ",") }).click();
    await page.getByRole("radio", { name: new RegExp("^" + picks[i] + "\\.") }).check();
  }
}

async function capture(page: Page, name: string) {
  const folder = process.env.ASSESSMENT_SCREENSHOTS;
  if (!folder) return;
  const focus = page.locator("#practice, #result-heading").first();
  if (await focus.count()) await focus.scrollIntoViewIfNeeded();
  await page.screenshot({ path: folder + "/" + name + ".png", fullPage: true });
}

test("mobile assessment validates, preserves changes and submits once for detailed results", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  let submissions = 0;
  await page.route(endpoint, async (route) => { submissions++; await route.continue(); });
  await start(page);
  const { promise: allowCompletion, resolve: releaseCompletion } = Promise.withResolvers<void>();
  await page.route(detail, async (route) => {
    const response = await route.fetch();
    const snapshot = await response.json();
    // Keep the completed snapshot behind the processing assertion, without changing polling.
    if (snapshot.status === "completed") await allowCompletion;
    await route.fulfill({ response });
  });
  await page.locator("#practice").scrollIntoViewIfNeeded();
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio", { name: /Luma Crest/ }).check();
  await page.getByRole("dialog").getByRole("button", { name: "Apply" }).click();
  await expect(page.locator(".guide-trigger")).toBeFocused();
  await capture(page, "assessment-mobile");
  await page.getByRole("button", { name: "Review submission" }).click();
  await expect(page.getByText(/Choose an answer for every question/)).toBeVisible();
  await expect(page.locator("#practice legend")).toBeFocused();
  await answer(page, ["A", "B", "C"]);
  await page.getByRole("button", { name: "Question 1, answered" }).click();
  await expect(page.getByRole("radio", { name: "A. Ampere" })).toBeChecked();
  await expect(page.locator("#practice legend")).toBeFocused();
  const ampere = page.getByRole("radio", { name: "A. Ampere" });
  await ampere.focus();
  await expect(ampere).toBeFocused();
  await page.keyboard.press("ArrowDown");
  await expect(page.getByRole("radio", { name: "B. Volt" })).toBeChecked();
  await expect(page.getByRole("progressbar", { name: "Answered 3 of 3" })).toBeVisible();
  await capture(page, "answers-selected");
  await page.getByRole("button", { name: "Review submission" }).click();
  await expect(page.getByRole("dialog", { name: "Submit your answers?" })).toBeVisible();
  await capture(page, "submission-confirmation");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Review submission" })).toBeFocused();
  await page.getByRole("button", { name: "Review submission" }).click();
  const acknowledgment = page.waitForResponse((response) =>
    response.url().endsWith("/submission") && response.request().method() === "POST");
  try {
    await page.getByRole("button", { name: "Submit answers", exact: true }).evaluate((button: HTMLButtonElement) => { button.click(); button.click(); });
    const response = await acknowledgment;
    expect(response.status()).toBe(202);
    expect(await response.json()).toMatchObject({ status: "scoring" });
    await expect(page.getByRole("heading", { name: "Assessment processing" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Assessment results" })).toHaveCount(0);
    await capture(page, "assessment-processing");
  } finally {
    releaseCompletion();
  }
  await expect(page.getByRole("heading", { name: "Assessment results" })).toBeVisible();
  await expect(page.getByText("2 of 3 correct")).toBeVisible();
  await expect(page.getByText("Possible misconception", { exact: true })).toBeVisible();
  await expect(page.getByText(/resolved an earlier observation/)).toBeVisible();
  expect(submissions).toBe(1);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await expect(page.locator('[data-agent-role="tracker"]')).toHaveText("Tracker");
  await expect(page.locator("header [data-guide-state]")).toContainText("Luma Crest");
  await capture(page, "detailed-results");
  if (process.env.ASSESSMENT_SCREENSHOTS) {
    await page.getByRole("listitem").filter({ hasText: "Possible misconception" }).screenshot({
      path: process.env.ASSESSMENT_SCREENSHOTS + "/tracker-feedback.png",
    });
  }
});

test("a completed first poll renders results without advancing another lesson", async ({ page, context }) => {
  await start(page);
  const firstLesson = page.url();
  const other = await context.newPage();
  await other.goto("/classroom");
  await other.getByRole("button", { name: "Start Ohm's law" }).click();
  await expect(other.getByRole("heading", { name: "Practice assessment" })).toBeVisible();
  expect(other.url()).not.toBe(firstLesson);

  // Simulate a worker finishing before the browser receives its first scoring snapshot.
  await page.route(detail, async (route) => {
    const first = await route.fetch();
    const snapshot = await first.json();
    await route.fulfill({ response: snapshot.status === "scoring" ? await route.fetch() : first });
  });
  await answer(page, ["A", "B", "C"]);
  await page.getByRole("button", { name: "Review submission" }).click();
  await page.getByRole("button", { name: "Submit answers", exact: true }).click();
  await expect(page.getByText("3 of 3 correct")).toBeVisible();
  await other.reload();
  await expect(other.getByRole("heading", { name: "Practice assessment" })).toBeVisible();
  await expect(other.getByRole("progressbar", { name: "Answered 0 of 3" })).toBeVisible();
});

test("uncertain submission rechecks state and reuses the exact key and body", async ({ page }) => {
  const commands: { key: string | undefined; body: string | null }[] = [];
  await page.route(endpoint, async (route) => {
    const request = route.request();
    commands.push({ key: request.headers()["idempotency-key"], body: request.postData() });
    if (commands.length === 1) await route.fulfill({ status: 503, json: { code: "gateway_unavailable" } });
    else await route.continue();
  });
  await start(page);
  await capture(page, "assessment-desktop");
  await answer(page, ["A", "B", "C"]);
  await page.getByRole("button", { name: "Review submission" }).click();
  await page.getByRole("button", { name: "Submit answers", exact: true }).click();
  await expect(page.getByText(/The submission was not confirmed/)).toBeVisible();
  await expect(page.getByRole("radio", { name: "C. Ohm" })).toBeChecked();
  await page.getByRole("button", { name: "Check submission and retry" }).click();
  await expect(page.getByText("3 of 3 correct")).toBeVisible();
  expect(commands).toHaveLength(2);
  expect(commands[0].key).toBeTruthy();
  expect(commands[1]).toEqual(commands[0]);
});

test("a lost accepted acknowledgment does not create a second submission", async ({ page }) => {
  let writes = 0;
  await page.route(endpoint, async (route) => {
    writes++;
    const accepted = await route.fetch();
    expect(accepted.status()).toBe(202);
    await route.fulfill({ status: 503, json: { code: "gateway_unavailable" } });
  });
  await start(page);
  await answer(page, ["D", "D", "D"]);
  await page.getByRole("button", { name: "Review submission" }).click();
  await page.getByRole("button", { name: "Submit answers", exact: true }).click();
  await page.getByRole("button", { name: "Check submission and retry" }).click();
  await expect(page.getByText("0 of 3 correct")).toBeVisible();
  expect(writes).toBe(1);
});

test("duplicate tabs reconcile a conflict without replacing accepted answers", async ({ page, context }) => {
  await start(page);
  const other = await context.newPage();
  await other.goto(page.url());
  await expect(other.getByRole("heading", { name: "Practice assessment" })).toBeVisible();
  await answer(other, ["D", "D", "D"]);
  await answer(page, ["A", "B", "C"]);
  await page.getByRole("button", { name: "Review submission" }).click();
  await page.getByRole("button", { name: "Submit answers", exact: true }).click();
  await expect(page.getByText("3 of 3 correct")).toBeVisible();
  await other.getByRole("button", { name: "Review submission" }).click();
  await other.getByRole("button", { name: "Submit answers", exact: true }).click();
  await expect(other.getByText("3 of 3 correct")).toBeVisible();
});

test("session expiry keeps the in-page draft and reloads the lesson after sign-in", async ({ page, context }) => {
  await page.route(endpoint, (route) => route.fulfill({ status: 401, json: { code: "unauthenticated" } }));
  await start(page);
  await answer(page, ["A", "B", "C"]);
  await page.getByRole("button", { name: "Review submission" }).click();
  await page.getByRole("button", { name: "Submit answers", exact: true }).click();
  await expect(page.getByText(/Your session expired/)).toBeVisible();
  await expect(page.getByRole("radio", { name: "C. Ohm" })).toBeChecked();
  const signIn = page.getByRole("link", { name: "Sign in", exact: true });
  await expect(signIn).toHaveAttribute("href", /^\/auth\/login\?next=%2Fclassroom%2F[0-9a-f-]+$/);
  const lessonUrl = page.url();
  await context.clearCookies();
  await signIn.click();
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(lessonUrl);
  await expect(page.getByRole("progressbar", { name: "Answered 0 of 3" })).toBeVisible();
});

test("expired and recovery snapshots show only permitted actions and scores", async ({ page }) => {
  await start(page);
  const lessonUrl = page.url();
  const lessonId = lessonUrl.split("/").at(-1);
  const snapshot = { lesson_id: lessonId, topic_id: "ohms-law", created_at: "2026-11-30T11:00:00Z" };
  await page.route(detail, (route) => route.fulfill({ json: { ...snapshot, status: "expired", reason: "gate_expired" } }));
  await page.reload();
  await expect(page.getByRole("heading", { name: "Start a new lesson" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Review submission" })).toHaveCount(0);
  await page.unroute(detail);
  await page.route(detail, (route) => route.fulfill({ json: {
    ...snapshot, status: "failed", reason: "recovery_required", retry_allowed: false,
    score: { correct_count: 1, total_count: 3, feedback_status: "unavailable" },
  } }));
  await page.reload();
  await expect(page.getByText("Accepted score: 1 of 3")).toBeVisible();
  await expect(page.getByText("Correct answer", { exact: true })).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Retry lesson" })).toHaveCount(0);
  await capture(page, "recovery-required");
  await page.unroute(detail);
  await page.route(detail, (route) => route.fulfill({ json: {
    ...snapshot, status: "completed",
    score: { correct_count: 0, total_count: 3, feedback_status: "unavailable" },
  } }));
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.getByText("0 of 3 correct")).toBeVisible();
  await expect(page.getByText("Additional feedback is unavailable. Your score is still recorded.")).toBeVisible();
  await capture(page, "dark-results");
});
test("reading preferences preserve local choices, reload discards only unsent work", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await start(page);
  const original = page.url();
  const writes: string[] = [];
  page.on("request", request => { if (request.method() === "POST") writes.push(request.url()); });
  const chosen = page.getByRole("radio").first();
  await chosen.check();
  await capture(page, "reading");
  await page.getByText("Choose guide").click();
  await page.getByRole("radio", { name: /Kit Fen/ }).check();
  await page.getByText("Apply").click();
  await expect(page.getByText("Kit Fen (AI)").first()).toBeVisible();
  await capture(page, "guide");
  await page.getByRole("button", { name: "Text only" }).click();
  await expect(page.locator("main svg[data-speaking]:visible")).toHaveCount(0);
  await expect(page.getByText("Unsubmitted choices", { exact: false })).toBeVisible();
  await capture(page, "text-only");
  await page.getByRole("button", { name: "Focus on practice" }).click();
  await expect(page.locator("#practice")).toBeFocused();
  await expect(page.locator("#discussion")).toHaveCount(0);
  await expect(chosen).toBeChecked();
  await capture(page, "focus");
  await page.getByRole("button", { name: "Return to lesson" }).click();
  await expect(chosen).toBeChecked();
  expect(writes).toEqual([]);
  await page.reload();
  await expect(chosen).not.toBeChecked();
  await expect(page.getByRole("progressbar", { name: "Answered 0 of 3" })).toBeVisible();
  await page.getByRole("button", { name: "Review submission" }).click();
  await expect(page.locator("#practice legend")).toHaveAccessibleDescription(/Choose an answer/);
  await page.emulateMedia({ colorScheme: "dark" });
  for (const width of [820, 390, 320]) {
    await page.setViewportSize({ width, height: 844 });
    if (width === 320) await page.evaluate(() => { document.documentElement.style.fontSize = "200%"; });
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    await capture(page, "dark-" + width);
  }
  expect(page.url()).toBe(original);
  expect(writes).toEqual([]);
});

test("interrupted lesson returns to the same practice and rejects a mismatched board", async ({ page }) => {
  await start(page);
  const original = page.url();
  const dropped = page.waitForEvent("requestfailed", r => r.url().includes("/api/classroom/lessons/"));
  await page.route(detail, route => route.abort(), { times: 1 });
  await page.reload();
  await dropped;
  await expect(page.getByText("Practice assessment")).toBeVisible();
  await page.route(detail, route => route.fulfill({ status: 502, json: {} }), { times: 1 });
  await page.reload();
  await expect(page.getByText("Lesson update interrupted")).toBeVisible();
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio", { name: /Luma Crest/ }).check();
  await page.getByRole("dialog").getByRole("button", { name: "Apply" }).click();
  await expect(page.locator(".guide-trigger")).toBeFocused();
  await expect(page.locator('[data-guide-state="paused"]')).toContainText("Luma Crest");
  await capture(page, "interrupted");
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByText("Practice assessment")).toBeVisible();
  await capture(page, "recovered");
  await page.route("**/study/visuals/ohms-law", route => route.fulfill({
    json: { topic_id: "other", curriculum_version: "test", steps: [{ title: "unrelated example" }] },
  }));
  const board = page.getByRole("button", { name: "Board", exact: true });
  await board.press("Enter");
  await expect(page.getByText(/board is unavailable/)).toBeVisible();
  await expect(page.getByText("unrelated example")).toHaveCount(0);
  await page.getByRole("button", { name: "Close board" }).click();
  await expect(board).toBeFocused();
  expect(page.url()).toBe(original);
});
