import { expect, test } from "@playwright/test";

test("reviewed visuals use the authenticated gateway and expose chart data", async ({ page }) => {
  await page.goto("/visuals");
  await expect(page).toHaveURL(/\/auth\/login$/);
  expect((await page.request.get("/api/classroom/study/visuals/ohms-law")).status()).toBe(401);
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/visuals");
  await expect(page.getByRole("heading", { name: "Relate voltage, current and resistance" })).toBeVisible();
  await page.getByRole("button", { name: "Next step" }).click();
  await expect(page.getByRole("heading", { name: "Read the slope" })).toBeVisible();
  await expect(page.getByRole("columnheader", { name: "Current (A)" })).toBeVisible();
  await expect(page.getByRole("table").getByRole("row").last()).toHaveText(/3\s*6/);
  await expect(page.getByRole("button", { name: "Next step" })).toBeDisabled();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  if (process.env.VISUAL_SCREENSHOTS) {
    await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/reviewed-visual-mobile.png", fullPage: true });
  }
  await page.getByLabel("Reviewed topic").selectOption("electric-power");
  await expect(page.getByRole("heading", { name: "Calculate electrical power" })).toBeVisible();
  await expect(page.getByRole("status")).toHaveText("Step 1 of 2");
  await page.getByRole("button", { name: "Save visual" }).click();
  await expect(page.getByText("Visual saved.")).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Electric power", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Calculate electrical power" })).toBeVisible();
  if (process.env.VISUAL_SCREENSHOTS) {
    await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/saved-visual-mobile.png", fullPage: true });
  }
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete saved Electric power" }).click();
  await expect(page.getByText("No saved visuals yet.")).toBeVisible();

});
