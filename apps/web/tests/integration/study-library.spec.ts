import { expect, test } from "@playwright/test";

const gateway = "/api/classroom/study/documents";
const file = { name: "Circuits.txt", mimeType: "text/plain", buffer: Buffer.from("Current flows in a closed circuit.\n<script>unsafe fixture</script>") };

test("private study materials travel through the real gateway and database", async ({ page }) => {
  await page.goto("/study");
  await expect(page).toHaveURL(/\/auth\/login$/);
  expect((await page.request.get(gateway)).status()).toBe(401);
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/study");
  await expect(page.getByText("No study documents yet.")).toBeVisible();
  const origin = new URL(page.url()).origin;
  const foreign = await page.request.post(gateway, { headers: {
    Origin: "https://foreign.invalid", "Content-Type": "text/plain", "X-Document-Name": file.name,
  }, data: file.buffer });
  expect(foreign.status()).toBe(403);
  const oversized = await page.request.post(gateway, { headers: {
    Origin: origin, "Content-Type": "text/plain", "X-Document-Name": file.name,
  }, data: Buffer.alloc(2 * 1024 * 1024 + 1, 65) });
  expect(oversized.status()).toBe(413);

  const upload = page.getByRole("button", { name: "Upload document" });
  await page.getByLabel("Study document", { exact: true }).setInputFiles(file);
  let releasePolling!: () => void;
  const pollingGate = new Promise<void>((resolve) => { releasePolling = resolve; });
  await page.route("**" + gateway, async (route) => {
    if (route.request().method() === "GET") await pollingGate;
    await route.continue();
  });
  try {
    await upload.click();
    await expect(page.getByText("Document accepted.")).toBeVisible();
    await expect(page.getByRole("status").filter({ hasText: /^Queued$/ })).toBeVisible();
    await expect(page.getByRole("button", { name: "Preview Circuits.txt" })).toHaveCount(0);
    if (process.env.STUDY_SCREENSHOTS) {
      await page.screenshot({ path: process.env.STUDY_SCREENSHOTS + "/study-upload-queued.png", fullPage: true });
    }
  } finally {
    releasePolling();
  }
  await expect(page.getByText("<script>unsafe fixture</script>", { exact: false })).toBeVisible();
  await expect(page.locator("script").filter({ hasText: /^unsafe fixture$/ })).toHaveCount(0);
  await page.getByLabel("Study document", { exact: true }).setInputFiles(file);
  await upload.click();
  await expect(page.getByText("This document is already in your library.")).toBeVisible();
  await expect(page.getByRole("listitem")).toHaveCount(1);
  const listing = await page.request.get(gateway);
  expect(listing.headers()["cache-control"]).toBe("private, no-store");
  const [saved] = await listing.json();
  const screenshot = process.env.STUDY_SCREENSHOTS;
  if (screenshot) await page.screenshot({ path: screenshot + "/study-mobile.png", fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.getByText("Account menu", { exact: true }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  if (screenshot) await page.screenshot({ path: screenshot + "/study-desktop-dark.png", fullPage: true });

  const remove = page.getByRole("button", { name: "Delete Circuits.txt" });
  await remove.click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(remove).toBeFocused();
  await remove.click();
  await page.getByRole("button", { name: "Delete document", exact: true }).click();
  await expect(page.getByText("Document deleted.")).toBeVisible();
  await expect(page.getByText("No study documents yet.")).toBeVisible();
  expect((await page.request.get(gateway + "/" + saved.id + "/pages/1")).status()).toBe(404);
});
