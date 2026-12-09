import { expect, test } from "@playwright/test";

test("timed mock exam seals answers, resumes and shows the authoritative result", async ({ page }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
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
  await page.getByRole("radio").first().click();
  await expect(page.getByText("1 of 2 answers saved")).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Resume exam" }).click();
  await expect(page.getByRole("radio").first()).toBeChecked();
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
});
