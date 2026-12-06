import { expect, test } from "@playwright/test";

test("Ask Anything saves a private conversation and opens a cited page", async ({ page }) => {
  await page.goto("/tutor");
  await expect(page).toHaveURL(/\/auth\/login$/);
  const path = "/api/classroom/study/conversations";
  expect((await page.request.get(path)).status()).toBe(401);
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/tutor");
  await expect(page.getByText("No conversations yet.")).toBeVisible();
  const origin = new URL(page.url()).origin;
  expect((await page.request.post(path, {
    headers: { Origin: "https://foreign.invalid", "Idempotency-Key": "foreign-tutor" },
    data: { title: "Foreign" },
  })).status()).toBe(403);
  const upload = await page.request.post("/api/classroom/study/documents", {
    headers: { "Idempotency-Key": crypto.randomUUID(), Origin: origin, "Content-Type": "text/plain", "X-Document-Name": "Voltage.txt" },
    data: Buffer.from("Voltage measures potential difference."),
  });
  expect(upload.ok()).toBe(true);
  const document = await upload.json();
  await expect.poll(async () => {
    const response = await page.request.get("/api/classroom/study/documents/" + document.id + "/pages/1");
    return response.status();
  }).toBe(200);
  await page.reload();
  await page.getByLabel("Conversation title").fill("Circuit review");
  await page.getByRole("button", { name: "Create conversation" }).click();
  await expect(page.getByRole("heading", { name: "Circuit review" })).toBeVisible();
  await page.getByRole("checkbox", { name: "Voltage.txt" }).check();
  await page.getByLabel("Your question").fill("What does voltage measure?");
  const accepted = page.waitForResponse((response) =>
    response.request().method() === "POST" && new URL(response.url()).pathname.endsWith("/turn-jobs"),
  );
  await page.getByRole("button", { name: "Ask tutor" }).click();
  const receipt = await accepted;
  expect(receipt.status()).toBe(202);
  expect(await receipt.json()).toMatchObject({ state: "queued" });
  const citation = page.getByRole("link", { name: "Voltage.txt · Page 1" });
  await expect(citation).toBeVisible();
  const captures = process.env.TUTOR_SCREENSHOTS;
  if (captures) await page.screenshot({ path: captures + "/tutor-cited-answer-mobile.png", fullPage: true });
  await citation.click();
  await expect(page.getByRole("heading", { name: "Extracted text · Voltage.txt" })).toBeVisible();
  await expect(page.getByText("Voltage measures potential difference.", { exact: true })).toBeVisible();

  const removed = await page.request.delete("/api/classroom/study/documents/" + document.id, { headers: { Origin: origin } });
  expect(removed.status()).toBe(204);
  await page.goto("/tutor");
  await page.getByRole("button", { name: "Circuit review", exact: true }).click();
  await expect(page.getByText("This answer was withdrawn because a source was deleted.")).toBeVisible();
  await expect(citation).toHaveCount(0);
  await page.getByRole("button", { name: "Delete conversation", exact: true }).click();
  await page.getByRole("button", { name: "Delete conversation permanently" }).click();
  await expect(page.getByText("No conversations yet.")).toBeVisible();
});