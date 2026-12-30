import { expect, test } from "./learner";

test("private notes generate from a source, preserve edits and withdraw deleted citations", async ({ page, learnerEmail }) => {
  const api = "/api/classroom/study/notes";
  await page.goto("/notes");
  await expect(page).toHaveURL(/\/auth\/login$/);
  expect((await page.request.get(api)).status()).toBe(401);
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  const origin = new URL(page.url()).origin;
  expect((await page.request.post(api, {
    headers: { Origin: "https://foreign.invalid", "Idempotency-Key": "not-allowed" },
    data: { kind: "topic", topic: "ohms-law" },
  })).status()).toBe(403);
  const uploaded = await page.request.post("/api/classroom/study/documents", {
    headers: { "Idempotency-Key": crypto.randomUUID(), Origin: origin, "Content-Type": "text/plain", "X-Document-Name": "Ohms.txt" },
    data: Buffer.from("Voltage equals current multiplied by resistance."),
  });
  expect(uploaded.ok()).toBe(true);
  const document = await uploaded.json();
  await expect.poll(async () => {
    const response = await page.request.get("/api/classroom/study/documents/" + document.id + "/pages/1");
    return response.status();
  }).toBe(200);
  await page.goto("/notes");
  await expect(page.getByText("No notes yet.")).toBeVisible();
  await page.getByLabel("Source type").selectOption("documents");
  await page.getByRole("checkbox", { name: "Ohms.txt" }).check();
  await page.getByLabel("What should the note cover?").fill("voltage");
  const accepted = page.waitForResponse((response) =>
    response.request().method() === "POST" && new URL(response.url()).pathname.endsWith("/generation-jobs"),
  );
  await page.getByRole("button", { name: "Generate note" }).click();
  const receipt = await accepted;
  expect(receipt.status()).toBe(202);
  expect(await receipt.json()).toMatchObject({ state: "queued" });
  await expect(page.getByRole("link", { name: "Ohms.txt · Page 1" })).toBeVisible();
  await expect(page.getByText(/<script>inert fixture<\/script>/)).toBeVisible();
  await expect(page.locator("script").filter({ hasText: /^inert fixture$/ })).toHaveCount(0);
  await page.getByLabel("Note title").fill("My voltage review");
  await page.getByLabel("Your notes", { exact: true }).fill("My own illustration");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Changes saved.")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  const captures = process.env.NOTES_SCREENSHOTS;
  if (captures) {
    await page.screenshot({ path: captures + "/study-note-mobile.png", fullPage: true });
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.screenshot({ path: captures + "/study-note-desktop.png", fullPage: true });
  }
  const [saved] = await (await page.request.get(api)).json();
  await page.getByLabel("Your notes", { exact: true }).fill("Unsaved local example");
  await expect(page.getByText("Unsaved changes", { exact: true })).toBeVisible();
  const competing = await page.request.post(api + "/" + saved.id, {
    headers: { Origin: origin, "Idempotency-Key": crypto.randomUUID() },
    data: { revision: 2, title: "My voltage review", learner_text: "My own illustration plus a second edit" },
  });
  expect(competing.ok()).toBe(true);
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText(/Copy your draft/)).toBeVisible();
  await expect(page.getByLabel("Your notes", { exact: true })).toHaveValue("Unsaved local example");
  if (captures) await page.screenshot({ path: captures + "/note-conflict.png", fullPage: true });
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Reload saved revision" }).press("Enter");
  await expect(page.getByLabel("Your notes", { exact: true })).toHaveValue("My own illustration plus a second edit");
  await page.getByLabel("Your notes", { exact: true }).fill("My own illustration");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Changes saved.")).toBeVisible();
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Download plain text" }).click(),
  ]);
  expect(download.suggestedFilename()).toBe("study-note.txt");
  const removed = await page.request.delete("/api/classroom/study/documents/" + document.id, { headers: { Origin: origin } });
  expect(removed.status()).toBe(204);
  await page.reload();
  await page.getByRole("button", { name: "My voltage review", exact: true }).click();
  await expect(page.getByText(/Your own notes are preserved/)).toBeVisible();
  await expect(page.getByLabel("Your notes", { exact: true })).toHaveValue("My own illustration");
  await expect(page.getByRole("link", { name: "Ohms.txt · Page 1" })).toHaveCount(0);
  await page.getByRole("button", { name: "Delete note", exact: true }).click();
  await page.getByRole("button", { name: "Delete note permanently" }).click();
  await expect(page.getByText("No notes yet.")).toBeVisible();
});