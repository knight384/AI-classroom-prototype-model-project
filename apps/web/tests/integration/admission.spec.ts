import { expect, signIn, test } from "./learner";

// Only the disposable API fixture installs this deliberately tiny policy.
if (process.env.BROWSER_ADMISSION_DRILL === "1") {
  const library = "/api/classroom/study/documents";
  const exams = "/api/classroom/study/mock-exams";
  const shots = process.env.STUDY_SCREENSHOTS;

  test("upload cooldown keeps the file and requires keyboard retry", async ({ page, learnerEmail }) => {
    await signIn(page, learnerEmail);
    await page.goto("/study");
    await expect(page.getByText("No study documents yet.")).toBeVisible();
    await page.getByText("Account menu", { exact: true }).click();
    await page.getByLabel("Theme").selectOption("dark");
    await page.getByText("Account menu", { exact: true }).click();
    await page.setViewportSize({ width: 390, height: 844 });
    const file = page.getByLabel("Study document", { exact: true });
    await file.setInputFiles({ name: "Revision.txt", mimeType: "text/plain", buffer: Buffer.from("Voltage is potential difference.") });
    const button = page.getByRole("button", { name: "Upload document" });
    const Origin = new URL(page.url()).origin;
    const first = await page.request.post(library, { headers: {
      Origin, "Idempotency-Key": crypto.randomUUID(), "X-Document-Name": "Lesson.txt", "Content-Type": "text/plain",
    }, data: Buffer.from("Synthetic lesson") });
    expect(first.ok()).toBeTruthy();
    const attempts: string[] = [];
    page.on("request", request => {
      if (request.url().endsWith(library) && request.method() === "POST") attempts.push(request.headers()["idempotency-key"]);
    });
    const denied = page.waitForResponse(response => response.status() === 429 && response.url().endsWith(library));
    await button.click();
    expect((await denied).headers()["retry-after"]).toBe("4");
    await expect(page.locator("form").getByRole("alert")).toContainText("Please wait 4 seconds");
    await expect(button).toBeFocused();
    await expect(button).toBeDisabled();
    await expect(file).toHaveValue(/Revision.txt$/);
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    if (shots) await page.screenshot({ path: shots + "/cooldown.png", fullPage: true });
    await page.keyboard.press("Enter");
    await expect(page.getByText("You can retry your upload.")).toBeVisible();
    expect(attempts).toHaveLength(1);
    await expect(button).toBeEnabled();
    if (shots) await page.screenshot({ path: shots + "/retry.png", fullPage: true });
    await button.press("Enter");
    await expect(page.getByText("Voltage is potential difference.")).toBeVisible();
    expect(attempts).toEqual([attempts[0], attempts[0]]);
    if (shots) await page.screenshot({ path: shots + "/recovered.png", fullPage: true });
  });

  for (const mode of ["standard", "adjusted"]) {
    test(mode + " exam and withdrawal during upload saturation", async ({ page, learnerEmail }) => {
      await signIn(page, learnerEmail);
      const Origin = new URL(page.url()).origin;
      const headers = () => ({ Origin, "Idempotency-Key": crypto.randomUUID() });
      const start = await page.request.post(exams, { headers: headers(), data: {
        mode, minutes: mode === "standard" ? 15 : 150, policy_version: 1,
        difficulty: "mixed", topics: ["ohms-law"], questions: 2,
      } });
      expect(start.ok()).toBeTruthy();
      const exam = await start.json();
      await page.goto("/exams/mock");
      await page.getByRole("button", { name: "Resume exam" }).click();
      await expect(page.getByRole("timer")).toBeVisible();
      const upload = () => page.request.post(library, { headers: {
        ...headers(), "Content-Type": "text/plain", "X-Document-Name": "Lesson.txt",
      }, data: Buffer.from("Synthetic lesson") });
      const doc = await (await upload()).json();
      expect((await upload()).status()).toBe(429);
      const attempt = exams + "/" + exam.id;
      expect((await (await page.request.get(attempt)).json()).deadline).toBe(exam.deadline);
      if (shots) await page.screenshot({ path: shots + "/" + mode + ".png", fullPage: true });
      expect((await page.request.delete(library + "/" + doc.id, { headers: { Origin } })).status()).toBe(204);
      const receipt = { headers: headers(), data: { answers: {}, revision: exam.revision } };
      const submitted = await page.request.post(attempt + "/submit", receipt);
      expect(submitted.ok()).toBeTruthy();
      const result = await submitted.json();
      expect(result.score).not.toBeNull();
      const recovered = await page.request.post(attempt + "/submit", receipt);
      expect(recovered.ok()).toBeTruthy();
      expect(await recovered.json()).toMatchObject({ id: exam.id, deadline: exam.deadline, score: result.score });
      await page.getByText("Account menu", { exact: true }).click();
      await page.getByRole("button", { name: "Sign out" }).click();
      await expect(page).toHaveURL(/\/auth\/login$/);
    });
  }
}
