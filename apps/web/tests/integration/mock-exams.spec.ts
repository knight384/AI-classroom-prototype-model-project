import { expect, signIn, test } from "./learner";

test("timed mock exam seals answers, resumes and shows the authoritative result", async ({ page, learnerEmail }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.addInitScript(() => {
    Object.defineProperty(window,"speechSynthesis",{value:Object.assign(new EventTarget(), {
      getVoices: () => [{lang:"en-US",localService:true,name:"Local"}],
      speak: () => { document.documentElement.dataset.spoken = "yes"; },
      cancel: () => {},
    })});
    Object.defineProperty(window,"SpeechSynthesisUtterance",{value:class {}});
  });
  await page.goto("/exams/mock");
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await page.getByLabel("Question count").fill("2");
  await expect(page.getByLabel("Time limit in minutes")).toHaveAccessibleDescription(/clock continues/);
  await page.getByLabel("Time limit in minutes").fill("5");
  const response = page.waitForResponse((item) => item.url().endsWith("/api/classroom/study/mock-exams")
    && item.request().method() === "POST");
  await page.getByRole("button", { name: "Start timed exam" }).click();
  await page.getByRole("button", { name: "Confirm start" }).click();
  const started = await (await response).json();
  expect(started.setup).toMatchObject({ mode: "standard", minutes: 5, policy_version: 1 });
  expect(started.score).toBeNull();
  await expect(page.getByRole("timer")).toBeVisible();
  await expect(page.locator("main").getByRole("button",{name:/^Read |microphone/i})).toHaveCount(0);
  expect(await page.locator("html").getAttribute("data-spoken")).toBeNull();
  expect(started.questions.every((item: object) => !("correct" in item) && !("explanation" in item))).toBe(true);
  await expect(page.getByRole("timer")).toBeVisible();
  await expect(page.getByText(/^Correct answer:/)).toHaveCount(0);
  let writes = 0;
  page.on("request", (request) => { if (request.method() === "POST" && request.url().includes("/api/classroom/")) writes++; });
  await page.getByText("Choose guide").click();
  await page.getByRole("radio", { name: /Tavi Reed/ }).check();
  if (process.env.EXAM_SCREENSHOTS) await page.screenshot({ path: process.env.EXAM_SCREENSHOTS + "/guide.png" });
  await page.getByText("Apply", { exact: true }).click();
  await expect(page.locator('header [data-guide-state="paused"]')).toHaveText(/Tavi Reed.*guidance paused/);
  await expect(page.getByText(/^Correct answer:/)).toHaveCount(0);
  expect(writes).toBe(0);
  // Choose a distractor from this published synthetic test topic so mistake review is deterministic.
  const correct = ["Ohm", "Potential difference and current", "14 V", "It falls from 6 A to 3 A."];
  const wrong = started.questions[0].options.find((option: { text: string }) => !correct.includes(option.text)).text;
  await page.getByRole("radio", { name: wrong, exact: true }).click();
  await expect(page.getByText("1 of 2 answers saved")).toBeVisible();
  await page.reload();
  const resumed = page.waitForResponse((item) => item.url().endsWith("/mock-exams/" + started.id));
  await page.getByRole("button", { name: "Resume exam" }).click();
  const recovered = await (await resumed).json();
  expect(recovered.questions).toEqual(started.questions);
  expect(recovered.deadline).toBe(started.deadline);
  expect(recovered.seconds_remaining).toBeLessThanOrEqual(started.seconds_remaining);
  expect(recovered.score).toBeNull();
  await expect(page.getByRole("timer")).toBeVisible();
  if (process.env.EXAM_SCREENSHOTS) await page.screenshot({ path: process.env.EXAM_SCREENSHOTS + "/resume.png", fullPage: true });
  await expect(page.getByRole("radio", { name: wrong, exact: true })).toBeChecked();
  await expect(page.getByRole("status").filter({hasText:"Five minutes or less"})).toHaveCount(1);
  await page.getByRole("button", { name: "Exam question 2" }).press("Enter");
  await expect(page.locator("legend[tabindex]")).toBeFocused();
  await expect(page.locator("legend[tabindex]")).toHaveText(started.questions[1].prompt);
  await expect(page.getByRole("radio").first()).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  const screenshots = process.env.EXAM_SCREENSHOTS;
  if (screenshots) await page.screenshot({ path: screenshots + "/mock-exam-mobile.png", fullPage: true });
  const submit = page.getByRole("button", { name: "Review exam submission" });
  await submit.press("Enter");
  await expect(page.getByRole("dialog")).toHaveAccessibleDescription(/questions unanswered/);
  await page.keyboard.press("Escape");
  await expect(submit).toBeFocused();
  await submit.press("Enter");
  await expect(page.getByRole("dialog", { name: "Submit timed exam?" })).toBeVisible();
  await page.getByRole("button", { name: "Submit timed exam", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Timed exam results" })).toBeVisible();
  if (screenshots) {
    await page.setViewportSize({ width: 820, height: 1100 });
    await page.getByText("Account menu", { exact: true }).click();
    await page.getByLabel("Theme").selectOption("dark");
    await page.getByText("Account menu", { exact: true }).click();
    await page.screenshot({ path: screenshots + "/results-tablet-dark.png", fullPage: true });
    await page.setViewportSize({ width: 390, height: 844 });
  }
  await expect(page.getByText(/1 unanswered/)).toBeVisible();
  await expect(page.getByText(/^Correct answer:/)).toHaveCount(2);
  const feedback = page.getByRole("button",{name:"Read exam feedback"});
  await expect(feedback).toHaveCount(2);
  await feedback.first().click();
  await expect(page.locator("html")).toHaveAttribute("data-spoken","yes");
  await page.getByRole("button",{name:"Stop narration"}).click();
  await page.reload();
  await page.getByRole("button", { name: "View exam results" }).click();
  await page.getByLabel("Show only incorrect and unanswered questions").check();
  await expect(page.getByText("Your answer: " + wrong, { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Question 2 · Unanswered" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Question 1 · Incorrect" })).toBeVisible();
  await expect(page.getByText(/You missed 2 of 2/)).toBeVisible();
  if (screenshots) await page.getByRole("region", { name: "Timed exam results" }).screenshot({
    path: screenshots + "/mock-mistake-review-mobile.png",
  });
});

const exams = "/api/classroom/study/mock-exams";

test("adjusted timing is keyboard accessible before start and survives a changed clock", async ({ page, learnerEmail }) => {
  const shots = process.env.TIMING_SCREENSHOTS;
  await signIn(page, learnerEmail);
  await page.setViewportSize({ width: 1440, height: 1024 });
  await page.goto("/exams/mock");
  await expect(page.getByRole("link", { name: "Untimed flashcard practice" })).toHaveAttribute("href", "/flashcards");
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await page.getByText("Choose guide").click();
  await page.getByRole("radio", { name: /Tavi Reed/ }).check();
  await page.getByText("Apply", { exact: true }).click();
  const duration = page.getByLabel("Time limit in minutes");
  await expect(duration).toHaveValue("15");
  await expect(duration).toHaveAttribute("max", "90");
  await duration.fill("90");
  await expect(duration).toHaveAttribute("aria-invalid", "false");
  await duration.fill("150");
  await expect(page.getByText("Enter a whole number from 5 to 90.")).toBeVisible();
  const start = page.getByRole("button", { name: "Start timed exam" });
  await expect(start).toBeDisabled();
  await page.getByRole("radio", { name: /Adjusted timing/ }).press("Space");
  await expect(duration).toHaveAttribute("max", "150");
  await expect(duration).toHaveValue("150");
  if (shots) await page.screenshot({ path: shots + "/selector.png", fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.getByText("Account menu", { exact: true }).click();
  const enlarged = await page.addStyleTag({ content: "html { font-size: 200% !important }" });
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await start.press("Enter");
  const dialog = page.getByRole("dialog", { name: "Confirm timed exam" });
  await expect(dialog).toHaveAccessibleDescription(/Adjusted timing for 150 minutes/);
  expect(await dialog.evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true);
  await page.keyboard.press("Escape");
  await expect(start).toBeFocused();
  expect(await (await page.request.get(exams)).json()).toEqual([]);
  await enlarged.evaluate(el => { el.parentNode?.removeChild(el); });
  await start.press("Enter");
  if (shots) await page.screenshot({ path: shots + "/confirm.png" });
  const response = page.waitForResponse(r => r.url().endsWith(exams) && r.request().method() === "POST");
  await page.getByRole("button", { name: "Confirm start" }).press("Enter");
  const started = await (await response).json();
  expect(started.setup).toMatchObject({ mode: "adjusted", policy_version: 1, minutes: 150 });
  expect(Date.parse(started.deadline) - Date.parse(started.started_at)).toBe(9000000);
  await expect(page.getByRole("heading", { name: "Exam in progress" })).toBeFocused();
  await expect(page.getByRole("timer")).toBeVisible();
  await expect(page.getByText(/guidance paused/).first()).toBeVisible();
  await expect(page.getByText("Adjusted timing · 150 minutes")).toBeVisible();
  await expect(duration).toHaveCount(0);
  await expect(page.getByText(/^Correct answer:/)).toHaveCount(0);
  if (shots) await page.screenshot({ path: shots + "/active.png", fullPage: true });
  await page.reload();
  const resume = page.getByRole("button", { name: "Resume exam" });
  await expect(resume).toBeVisible();
  await page.evaluate(() => { const now = Date.now(); Date.now = () => now - 86400000; });
  const recovered = page.waitForResponse(r => r.url().endsWith(exams + "/" + started.id));
  await resume.press("Enter");
  const saved = await (await recovered).json();
  expect(saved.deadline).toBe(started.deadline);
  expect(saved.seconds_remaining).toBeLessThanOrEqual(started.seconds_remaining);
  expect(saved.score).toBeNull();
  await expect(page.getByRole("timer")).toBeVisible();
});

test("signed timing policy rejects forged, stale and out-of-range commands", async ({ page, request, learnerEmail }) => {
  expect((await request.get(exams + "/timing")).status()).toBe(401);
  await signIn(page, learnerEmail);
  const policy = await (await page.request.get(exams + "/timing")).json();
  expect(policy.adjusted_max_minutes).toBeGreaterThanOrEqual(10 * policy.default_minutes);
  const setup = { mode: "adjusted", policy_version: policy.version, minutes: 150,
    difficulty: "mixed", topics: ["ohms-law"], questions: 2 };
  const post = (patch: object) => page.request.post(exams, {
    headers: { Origin: new URL(page.url()).origin, "Idempotency-Key": crypto.randomUUID() },
    data: { ...setup, ...patch },
  });
  for (const invalid of [{ minutes: 151 }, { mode: "untimed" }, { deadline: "2099-12-31" }]) {
    expect((await post(invalid)).status()).toBe(422);
  }
  expect((await post({ policy_version: policy.version + 1 })).status()).toBe(409);
  expect((await post({ mode: "standard", minutes: 15, policy_version: policy.version + 1 })).status()).toBe(409);
  expect(await (await page.request.get(exams)).json()).toEqual([]);
});

test("retry after lost adjusted start acknowledgement keeps the first deadline", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/exams/mock");
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await page.getByRole("radio", { name: /Adjusted timing/ }).check();
  await page.getByLabel("Time limit in minutes").fill("149");
  const start = page.getByRole("button", { name: "Start timed exam" });
  const confirm = page.getByRole("button", { name: "Confirm start" });
  await start.click();
  let accepted: { id: string; deadline: string } | undefined;
  await page.route("**" + exams, async route => {
    const original = await route.fetch();
    expect(original.status()).toBe(201);
    accepted = await original.json();
    await route.abort("connectionreset");
  }, { times: 1 });
  await confirm.click();
  await expect(page.getByRole("alert").filter({ hasText: "Could not confirm" })).toBeVisible();
  await start.click();
  const replay = page.waitForResponse(r => r.url().endsWith(exams) && r.request().method() === "POST");
  await confirm.click();
  expect(accepted).toBeDefined();
  expect(await (await replay).json()).toMatchObject({ id: accepted?.id, deadline: accepted?.deadline });
  await expect(page.getByRole("timer")).toBeVisible();
  expect(await (await page.request.get(exams)).json()).toHaveLength(1);
});

test("setup waits for history and resume remains independent of timing metadata", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  await page.route("**" + exams, async route => {
    const history = await route.fetch();
    await held;
    await route.fulfill({ response: history });
  }, { times: 1 });
  const policy = page.waitForResponse(response => response.url().endsWith(exams + "/timing"));
  try {
    await page.goto("/exams/mock");
    expect((await policy).status()).toBe(200);
    await expect(page.getByText("Loading attempts.")).toBeVisible();
    await expect(page.getByLabel("Question count")).toHaveCount(0);
    await expect(page.getByRole("heading", { name: "New timed exam" })).toHaveCount(0);
  } finally {
    release();
  }
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await page.getByRole("button", { name: "Start timed exam" }).click();
  await page.getByRole("button", { name: "Confirm start" }).click();
  await expect(page.getByRole("timer")).toBeVisible();

  await page.route("**" + exams + "/timing", route => route.abort());
  await page.reload();
  await page.getByRole("button", { name: "Resume exam" }).press("Enter");
  await expect(page.getByRole("timer")).toBeVisible();
  await expect(page.getByLabel("Question count")).toHaveCount(0);
});

test("expired exam session resumes only through sign-in without extending the deadline", async ({page, context, learnerEmail}) => {
  await signIn(page, learnerEmail);
  await page.goto("/exams/mock");
  await page.getByLabel("Ohm's law", {exact:true}).check();
  await page.getByLabel("Question count").fill("2");
  const start = page.waitForResponse(r => r.url().endsWith("/study/mock-exams") && r.request().method() === "POST");
  await page.getByRole("button", {name:"Start timed exam"}).click();
  await page.getByRole("button", {name:"Confirm start"}).click();
  const saved = await (await start).json();
  await expect(page.getByRole("timer")).toBeVisible();
  await context.clearCookies();
  const denied = page.waitForResponse(r => r.url().endsWith("/answers") && r.request().method() === "POST");
  await page.getByRole("radio").first().press("Space");
  expect((await denied).status()).toBe(401);
  await expect(page.getByRole("main").getByRole("alert")).toContainText("exam clock continues");
  await expect(page.getByRole("radio")).toHaveCount(0);
  await page.getByRole("main").getByRole("link", { name:"Sign in again" }).click();
  await expect(page.getByText(/Sign in with the same account/)).toBeVisible();
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", {exact:true}).fill("synthetic-success");
  await page.getByRole("button", {name:"Sign in"}).click();
  const resume = page.waitForResponse(r => r.url().endsWith("/mock-exams/" + saved.id));
  await page.getByRole("button", {name:"Resume exam"}).click();
  const restored = await (await resume).json();
  expect(restored.deadline).toBe(saved.deadline);
  expect(restored.score).toBeNull();
  await page.getByRole("button", { name: "Review exam submission" }).click();
  const receipt = page.waitForResponse(r => r.url().endsWith("/mock-exams/" + saved.id + "/submit"));
  await page.getByRole("button", { name: "Submit timed exam", exact: true }).click();
  const accepted = await (await receipt).json();
  expect(accepted.score).not.toBeNull();
  await context.clearCookies();
  await signIn(page, learnerEmail);
  await page.goto("/exams/mock");
  const reopened = page.waitForResponse(r => r.url().endsWith("/mock-exams/" + saved.id));
  await page.getByRole("button", { name: "View exam results" }).click();
  const result = await (await reopened).json();
  expect(result.score).toEqual(accepted.score);
  expect(result.id).toBe(saved.id);
  expect(restored.questions.every((q: object) => !("correct" in q) && !("explanation" in q))).toBe(true);
});
