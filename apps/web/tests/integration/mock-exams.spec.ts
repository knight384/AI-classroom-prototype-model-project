import { expect, test } from "./learner";

test("timed mock exam seals answers, resumes and shows the authoritative result", async ({ page, learnerEmail }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/exams/mock");
  await page.getByLabel("Ohm's law", { exact: true }).check();
  await page.getByLabel("Question count").fill("2");
  await page.getByLabel("Time limit in minutes").fill("5");
  const response = page.waitForResponse((item) => item.url().endsWith("/api/classroom/study/mock-exams")
    && item.request().method() === "POST");
  await page.getByRole("button", { name: "Start timed exam" }).click();
  const started = await (await response).json();
  expect(started.score).toBeNull();
  expect(started.questions.every((item: object) => !("correct" in item) && !("explanation" in item))).toBe(true);
  await expect(page.getByRole("timer")).toBeVisible();
  // Choose a distractor from this published synthetic test topic so mistake review is deterministic.
  const correct = ["Ohm", "Potential difference and current", "14 V", "It falls from 6 A to 3 A."];
  const wrong = started.questions[0].options.find((option: { text: string }) => !correct.includes(option.text)).text;
  await page.getByRole("radio", { name: wrong, exact: true }).click();
  await expect(page.getByText("1 of 2 answers saved")).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Resume exam" }).click();
  await expect(page.getByRole("radio", { name: wrong, exact: true })).toBeChecked();
  await page.getByRole("button", { name: "Exam question 2" }).click();
  await expect(page.getByRole("radio").first()).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  const screenshots = process.env.EXAM_SCREENSHOTS;
  if (screenshots) await page.screenshot({ path: screenshots + "/mock-exam-mobile.png", fullPage: true });
  await page.getByRole("button", { name: "Review exam submission" }).click();
  await expect(page.getByRole("dialog", { name: "Submit timed exam?" })).toBeVisible();
  await page.getByRole("button", { name: "Submit timed exam", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Timed exam results" })).toBeVisible();
  await expect(page.getByText(/1 unanswered/)).toBeVisible();
  await expect(page.getByText(/^Correct answer:/)).toHaveCount(2);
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
