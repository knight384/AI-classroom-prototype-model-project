import { expect, test, signIn } from "./learner";

test("private examination goals survive reload and support versioned edits", async ({ page, learnerEmail }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/exams");
  const save = page.getByRole("button", { name: "Save goal" });
  await expect(save).toBeDisabled();
  await expect(page.getByText("Priority topics")).toHaveCount(0);
  await expect(page.getByText("Choose a reviewed topic to save.")).toBeVisible();
  const shots = process.env.EXAM_SCREENSHOTS;
  if (shots) await page.screenshot({ path: shots + "/prerequisites.png", fullPage: true });
  await page.getByLabel("Exam title").fill("Circuit theory practice exam");
  const date = new Date();
  date.setDate(date.getDate() + 15);
  await page.getByLabel("Exam date").fill(date.toISOString().slice(0, 10));
  await page.getByLabel("Daily study minutes").fill("45");
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await page.getByLabel("Prioritize Ohm's law", { exact: true }).check();
  await page.getByLabel("Ohm's law", { exact: true }).uncheck();
  await expect(page.getByText("Priority topics")).toHaveCount(0);
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await expect(page.getByLabel("Prioritize Ohm's law")).not.toBeChecked();
  await page.getByLabel("Prioritize Ohm's law").check();
  for (const day of ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]) {
    await page.getByLabel(day, { exact: true }).uncheck();
  }
  await expect(save).toBeDisabled();
  await expect(page.getByText("Choose at least one study day.")).toBeVisible();
  for (const day of ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]) {
    await page.getByLabel(day, { exact: true }).check();
  }
  let creates = 0;
  page.on("request", (request) => {
    if (request.method() === "POST" && request.url().endsWith("/study/exam-goals")) creates++;
  });
  await save.focus();
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  await expect(page.getByText("Goal saved.")).toBeVisible();
  expect(creates).toBe(1);
  await expect(page.getByText("Goal saved.")).toBeVisible();
  await page.reload();
  await expect(page.getByRole("heading", { name: "Circuit theory practice exam" })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio", { name: /Luma Crest/ }).check();
  await page.getByRole("dialog").getByRole("button", { name: "Apply" }).click();
  await expect(page.locator(".guide-trigger")).toBeFocused();
  await expect(page.locator("header [data-guide-state]")).toContainText("Luma Crest");
  const screenshots = process.env.EXAM_SCREENSHOTS;
  if (screenshots) await page.screenshot({ path: screenshots + "/exam-goals-mobile.png", fullPage: true });
  await page.getByRole("button", { name: "Edit goal" }).click();
  await expect(page.getByLabel("Exam title")).toBeFocused();
  await page.getByLabel("Daily study minutes").fill("60");
  await page.getByRole("button", { name: "Save goal" }).click();
  // The setup hint also ends in "360 minutes per study day". Wait for the saved revision.
  const savedGoal = page.getByRole("article").filter({
    has: page.getByRole("heading", { name: "Circuit theory practice exam", exact: true }),
  });
  await expect(savedGoal.getByText(/\b60 minutes per study day$/)).toBeVisible();
  await page.getByRole("button", { name: "Preview study plan" }).click();
  await expect(page.getByText(/scheduled minutes across/)).toBeVisible();
  await expect(page.locator('[aria-label="Study plan preview"] [data-guide-state]')).toContainText("Luma Crest");
  await expect(page.getByText(/Final topic review/)).toBeVisible();
  if (screenshots) await page.screenshot({ path: screenshots + "/study-plan-mobile.png", fullPage: true });
  await page.getByRole("button", { name: "Open study checklist" }).click();
  await page.getByRole("button", { name: "Save a study checklist" }).click();
  await expect(page.getByText("Checklist saved.")).toBeVisible();
  await page.getByRole("button", { name: /Mark .* done/ }).first().click();
  await expect(page.getByText(/^1 of \d+ activities completed/)).toBeVisible();
  await page.reload();
  await page.route("**/checklist", async (route) => {
    const response = await route.fetch();
    const payload = await response.json();
    // Exercise the missed-state UI using an advanced synthetic day, never a server mutation.
    await route.fulfill({ response, json: { ...payload, checklist: { ...payload.checklist, today: "2099-12-31" } } });
  }, { times: 1 });
  await page.getByRole("button", { name: "Open study checklist" }).click();
  await expect(page.getByText(/Missed work stays/)).toBeVisible();
  if (screenshots) await page.screenshot({ path: screenshots + "/missed-synthetic.png", fullPage: true });
  await page.getByRole("button", { name: "Reschedule missed or unassigned activities" }).click();
  await expect(page.getByText("Available study slots updated.")).toBeVisible();
  await expect(page.getByText(/Missed work stays/)).toHaveCount(0);
  await page.getByRole("button", { name: "Reload study checklist" }).click();
  await expect(page.getByText(/^1 of \d+ activities completed/)).toBeVisible();
  if (screenshots) await page.screenshot({ path: screenshots + "/study-checklist-mobile.png", fullPage: true });
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete goal" }).click();
  await expect(page.getByText("No examination goals yet.")).toBeVisible();
});

test("unavailable curriculum preserves goal edits through retry", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.setViewportSize({ width: 320, height: 800 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  let calls = 0;
  await page.route("**/api/classroom/topics", (route) => {
    calls++;
    if (calls === 1) return route.fulfill({ status: 403, json: {} });
    if (calls === 2) return route.fulfill({ json: [] });
    return route.continue();
  });
  await page.goto("/exams");
  await page.getByLabel("Exam title").fill("Keep this title");
  await page.getByRole("button", { name: "Reload goals" }).press("Enter");
  await expect(page.getByText("No reviewed topics available.")).toBeVisible();
  await page.getByRole("button", { name: "Retry topics" }).press("Enter");
  await expect(page.getByLabel("Ohm's law", { exact: true })).toBeVisible();
  await expect(page.getByLabel("Exam title")).toHaveValue("Keep this title");
  await page.addStyleTag({ content: "html { font-size:125% !important }" });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  const shots = process.env.EXAM_SCREENSHOTS;
  if (shots) await page.screenshot({ path: shots + "/goals-320.png", fullPage: true });
});
