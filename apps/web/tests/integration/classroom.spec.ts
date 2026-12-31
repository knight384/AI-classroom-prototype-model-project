import type { Page } from "@playwright/test";
import { expect, signIn, test } from "./learner";

async function answer(page: Page, choices: string[]) {
  for (const [index, choice] of choices.entries()) {
    await page.getByRole("button", { name: new RegExp("^Question " + (index + 1) + ",") }).click();
    await page.getByRole("radio", { name: new RegExp("^" + choice + "\\.") }).check();
  }
  await page.getByRole("button", { name: "Review submission" }).click();
  await expect(page.getByRole("dialog", { name: "Submit your answers?" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Review submission" })).toBeFocused();
  await page.getByRole("button", { name: "Review submission" }).click();
  await page.getByRole("button", { name: "Submit answers", exact: true }).click();
}

test("real worker scores, adapts and clears memory while preserving owned history", async ({ page, context, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/classroom");
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  await expect(page.getByRole("heading", { name: "Practice assessment" })).toBeVisible({ timeout: 15_000 });
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio", { name: /Luma Crest/ }).check();
  await page.getByRole("dialog").getByRole("button", { name: "Apply" }).click();
  await expect(page.locator(".guide-trigger")).toBeFocused();
  await expect(page.locator("#discussion [data-guide-state]")).toContainText("Luma Crest");
  for (const role of ["Teacher", "Classmate", "Quiz Master"]) {
    const label = page.getByText(role, { exact: true }).first();
    await expect(label).toBeVisible();
    await expect(label.locator("svg")).toHaveAttribute("aria-hidden", "true");
  }
  if (process.env.CHARACTER_SCREENSHOTS) {
    await page.screenshot({ path: process.env.CHARACTER_SCREENSHOTS + "/classroom-portraits.png", fullPage: true });
  }
  const firstLesson = page.url();
  const lessonId = firstLesson.split("/").at(-1);
  const gatewayLesson = "/api/classroom/lessons/" + lessonId;
  const practice = await page.request.get(gatewayLesson);
  expect(await practice.text()).not.toContain("correct_choice");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);

  let lostAcknowledgment = false;
  await page.route("**/submission", async (route) => {
    const response = await route.fetch();
    expect(response.status()).toBe(202);
    lostAcknowledgment = true;
    await route.abort("connectionreset");
  }, { times: 1 });
  await answer(page, ["D", "B", "C"]);
  await expect(page.getByText(/submission was not confirmed/)).toBeVisible();
  expect(lostAcknowledgment).toBe(true);
  await page.getByRole("button", { name: "Check submission and retry" }).click();
  await expect(page.getByText("2 of 3 correct")).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText("Possible misconception", { exact: true })).toBeVisible();
  await expect(page.getByText("Tracker", { exact: true }).first().locator("svg")).toHaveAttribute("aria-hidden", "true");

  await page.goto("/flashcards");
  await page.getByLabel("New deck name").fill("Assessment corrections");
  await page.getByRole("button", { name: "Create deck" }).click();
  for (const kind of ["misconception", "mistake"]) {
    await page.getByLabel("Source type").selectOption(kind);
    await page.getByLabel("Source", { exact: true }).selectOption(lessonId!);
    await page.getByLabel("Incorrect question").selectOption({ index: 1 });
    const created = page.waitForResponse((response) =>
      response.url().endsWith("/card-jobs") && response.request().method() === "POST");
    await page.getByRole("button", { name: "Generate drafts" }).click();
    const batch = await (await created).json() as { id: string };
    const first = page.getByTestId("draft-" + batch.id + "-0");
    const second = page.getByTestId("draft-" + batch.id + "-1");
    await expect(first).toBeVisible();
    await expect(second).toBeVisible();
    if (kind === "mistake") {
      // Hold reconciliation after acceptance to exercise the gap between POST and list refresh.
      let resume!: () => void;
      const held = new Promise<void>((resolve) => { resume = resolve; });
      const list = "**/card-jobs";
      const refreshed = page.waitForResponse((response) =>
        response.url().endsWith("/card-jobs") && response.request().method() === "GET");
      await page.route(list, async (route) => {
        const response = await route.fetch();
        await held;
        await route.fulfill({ response });
      }, { times: 1 });
      try {
        await first.getByRole("button", { name: "Accept draft" }).click();
        await expect(page.getByText(/From a verified assessment mistake/)).toBeVisible();
        await expect(first).toHaveCount(0);
      } finally {
        resume();
        expect((await refreshed).status()).toBe(200);
      }
    } else {
      await expect(page.getByRole("link", { name: "Source assessment with a tentative misconception" })).toBeVisible();
      const screenshots = process.env.FLASHCARD_SCREENSHOTS;
      if (screenshots) await page.screenshot({ path: screenshots + "/assessment-source-mobile.png", fullPage: true });
      await first.getByRole("button", { name: "Reject draft" }).click();
      await expect(first).toHaveCount(0);
    }
    await second.getByRole("button", { name: "Reject draft" }).click();
    await expect(second).toHaveCount(0);
    const result = await page.request.get((await created).url());
    expect(result.status()).toBe(200);
    const batches = await result.json() as { id: string; cards: { index: number; state: string }[] }[];
    expect(batches.find((row) => row.id === batch.id)?.cards).toEqual([
      expect.objectContaining({ index: 0, state: kind === "mistake" ? "accepted" : "rejected" }),
      expect.objectContaining({ index: 1, state: "rejected" }),
    ]);
  }
  await page.goto(firstLesson);

  await context.clearCookies();
  expect((await page.request.get(gatewayLesson)).status()).toBe(401);
  await page.goto(firstLesson);
  await expect(page).toHaveURL(/\/auth\/login$/);
  await signIn(page, learnerEmail);
  await page.goto(firstLesson);
  await expect(page.getByText("2 of 3 correct")).toBeVisible();

  await page.getByRole("link", { name: "Choose another topic" }).click();
  await page.getByRole("button", { name: "Start Electric power" }).click();
  await expect(page.getByText("Includes a review question from previous practice.")).toBeVisible({ timeout: 15_000 });
  if (process.env.ASSESSMENT_SCREENSHOTS) await page.screenshot({
    path: process.env.ASSESSMENT_SCREENSHOTS + "/adaptive.png", fullPage: true,
  });
  await answer(page, ["A", "B", "C"]);
  await expect(page.getByText(/resolved an earlier observation/)).toBeVisible({ timeout: 15_000 });
  await page.goto("/memory");
  await expect(page.getByText("Resolved by later practice", { exact: true })).toBeVisible();
  const screenshots = process.env.INTEGRATION_SCREENSHOTS;
  if (screenshots) await page.screenshot({ path: screenshots + "/resolved-memory.png", fullPage: true });
  await page.getByRole("button", { name: "Clear learning memory" }).click();
  await page.getByRole("button", { name: "Clear memory", exact: true }).click();
  await expect(page.getByText("Memory clearing and checkpoint cleanup are complete.")).toBeVisible({ timeout: 15_000 });
  await expect(page.getByText("No saved observations.")).toBeVisible();
  await page.goto("/flashcards");
  await page.getByRole("button", { name: "Assessment corrections" }).click();
  await expect(page.getByText("No cards in this deck yet.")).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete deck" }).click();
  await expect(page.getByText("Deck and cards deleted.")).toBeVisible();
  await page.goto("/history");
  await expect(page.getByRole("link", { name: "View lesson" })).toHaveCount(2);
  await page.goto(firstLesson);
  await expect(page.getByText("2 of 3 correct")).toBeVisible();
  await expect(page.getByText("Additional feedback was cleared.")).toBeVisible();
});
test("a completed lesson supplies a private study note and a source-linked whiteboard", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/classroom");
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  await expect(page.getByRole("heading", { name: "Practice assessment" })).toBeVisible({ timeout: 15_000 });
  const lessonPath = new URL(page.url()).pathname;
  const lesson = lessonPath.split("/").at(-1)!;
  await answer(page, ["A", "B", "C"]);
  await expect(page.getByRole("heading", { name: "Assessment results" })).toBeVisible({ timeout: 15_000 });
  await page.goto("/notes");
  await page.getByLabel("Source type").selectOption("lesson");
  await page.getByLabel("Completed lesson", { exact: true }).selectOption(lesson);
  await page.getByRole("button", { name: "Generate note" }).click();
  await expect(page.getByRole("heading", { name: "Circuit fundamentals" })).toBeVisible();
  await page.goto("/visuals");
  await page.getByRole("button", { name: "Topics, saved visuals and generation" }).press("Enter");

  await page.getByLabel("Source type").selectOption("lesson");
  await page.getByLabel("Source", { exact: true }).selectOption(lesson);
  await page.getByRole("button", { name: "Generate visual" }).click();
  await expect(page.getByRole("link", { name: "Open source lesson" })).toHaveAttribute("href", lessonPath);
});

test("dashboard resumes owned practice and reopens the completed result", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/dashboard");
  await expect(page.getByText("No lessons yet.")).toBeVisible();
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  const practice = page.getByRole("heading", { name: "Practice assessment" });
  await expect(practice).toBeVisible({ timeout: 15_000 });
  const lesson = page.url();
  await page.goto("/dashboard");
  await page.getByRole("link", { name: "Continue learning" }).click();
  await expect(page).toHaveURL(lesson);
  await expect(practice).toBeVisible();
  await answer(page, ["D", "B", "C"]);
  const result = page.getByText("2 of 3 correct");
  await expect(result).toBeVisible({ timeout: 15_000 });
  await page.goto("/dashboard");
  await page.getByRole("link", { name: "View lesson" }).click();
  await expect(page).toHaveURL(lesson);
  await expect(result).toBeVisible();
  const history = await page.request.get("/api/classroom/lessons?limit=5");
  expect((await history.json()).items).toHaveLength(1);
});

test("the lesson opens a matching reviewed example without creating a second lesson", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/classroom");
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  await expect(page.getByRole("heading", { name: "Practice assessment" })).toBeVisible({ timeout: 15_000 });
  const url = page.url();
  const writes: string[] = [];
  page.on("request", request => { if (request.method() === "POST") writes.push(request.url()); });
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio", { name: /Luma Crest/ }).check();
  await page.getByRole("dialog").getByRole("button", { name: "Apply" }).click();
  await expect(page.locator(".guide-trigger")).toBeFocused();
  await page.getByRole("button", { name: "Open worked example" }).click();
  await expect(page.locator('[data-guide-state="explaining"]')).toContainText("Luma Crest");
  await expect(page.getByRole("list", { name: "Circuit components" })).toBeVisible();
  await expect(page.getByText("V = I × R", { exact: true })).toBeVisible();
  const directory = process.env.ASSESSMENT_SCREENSHOTS;
  if (directory) await page.screenshot({ path: directory + "/board.png", fullPage: true });
  await page.getByRole("button", { name: "Show all" }).click();
  await expect(page.getByRole("heading", { name: /Read the slope/ })).toBeFocused();
  await expect(page.getByText("Showing 2 of 2 steps")).toBeVisible();
  for (const width of [1440, 820, 390]) {
    await page.setViewportSize({ width, height: 900 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    if (directory) await page.screenshot({ path: directory + "/example-" + width + ".png", fullPage: true });
  }
  await page.getByRole("button", { name: "Focus on practice" }).click();
  await expect(page.locator("#lesson-board")).toHaveCount(0);
  expect(page.url()).toBe(url);
  expect(writes).toEqual([]);
});
