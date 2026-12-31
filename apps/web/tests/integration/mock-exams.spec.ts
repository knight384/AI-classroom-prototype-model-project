import { expect, test } from "./learner";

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
  const started = await (await response).json();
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
