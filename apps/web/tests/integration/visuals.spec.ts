import { expect, test } from "./learner";

test("reviewed visuals use the authenticated gateway and expose chart data", async ({ page, learnerEmail }) => {
  await page.goto("/visuals");
  await expect(page).toHaveURL(/\/auth\/login$/);
  expect((await page.request.get("/api/classroom/study/visuals/ohms-law")).status()).toBe(401);
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/visuals");
  await expect(page.getByRole("heading", { name: "Relate voltage, current and resistance" })).toBeVisible();
  await page.getByRole("button", { name: "Next step" }).press("Enter");
  await expect(page.locator("#visual-step-title")).toBeFocused();
  await expect(page.locator("#diagram")).toHaveAccessibleDescription(/.+/);
  await expect(page.getByRole("heading", { name: "Read the slope" })).toBeVisible();
  await expect(page.getByRole("columnheader", { name: "Current (A)" })).toBeVisible();
  await expect(page.getByRole("table").getByRole("row").last()).toHaveText(/3\s*6/);
  await expect(page.getByRole("button", { name: "Next step" })).toBeDisabled();
  const annotation = page.getByLabel("Your step annotation");
  await annotation.fill("<script>My gradient note</script>");
  await page.getByRole("button", { name: "Previous step" }).click();
  await expect(annotation).toHaveValue("");
  await page.getByRole("button", { name: "Next step" }).press("Enter");
  await expect(page.locator("#visual-step-title")).toBeFocused();
  await expect(page.locator("#diagram")).toHaveAccessibleDescription(/.+/);
  await expect(annotation).toHaveValue("<script>My gradient note</script>");
  const graph = page.getByRole("button", { name: "Trace graph" });
  await expect(graph).toBeVisible();
  expect(await graph.evaluate((button: HTMLButtonElement) => {
    button.click();
    return button.closest("figure")?.querySelector("polyline")?.getAnimations()[0]?.effect?.getTiming().duration;
  })).toBe(900);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(graph).toBeHidden();
  await expect(page.getByRole("table")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  if (process.env.VISUAL_SCREENSHOTS) {
    await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/whiteboard-annotation-mobile.png", fullPage: true });
  }
  await page.setViewportSize({ width: 320, height: 800 });
  await page.addStyleTag({ content: "html { font-size: 125% !important }" });
  await page.getByRole("link", { name: "Jump to diagram" }).press("Enter");
  await expect(page.locator("#diagram")).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  if (process.env.VISUAL_SCREENSHOTS) await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/board-320.png", fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Topics, saved visuals and generation" }).press("Enter");
  await page.getByLabel("Reviewed topic").selectOption("electric-power");
  await expect(annotation).toHaveValue("");
  await expect(page.getByRole("heading", { name: "Calculate electrical power" })).toBeVisible();
  await expect(page.getByText("Step 1 of 2", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Save visual" }).click();
  await expect(page.getByText("Visual saved.")).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Topics, saved visuals and generation" }).press("Enter");
  await page.getByRole("button", { name: "Electric power", exact: true }).press("Enter");
  await expect(page.getByRole("heading", { name: "Calculate electrical power" })).toBeVisible();
  if (process.env.VISUAL_SCREENSHOTS) {
    await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/saved-visual-mobile.png", fullPage: true });
  }
  await expect(page.locator("#diagram")).toBeFocused();
  await page.getByRole("button", { name: "Topics, saved visuals and generation" }).press("Enter");
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete saved Electric power" }).click();
  await expect(page.getByText("No saved visuals yet.")).toBeVisible();
  const origin = new URL(page.url()).origin;
  const upload = await page.request.post("/api/classroom/study/documents", {
    headers: { Origin: origin, "Content-Type": "text/plain", "X-Document-Name": "Visual-source.txt",
      "Idempotency-Key": crypto.randomUUID() },
    data: Buffer.from("Voltage measures potential difference."),
  });
  expect(upload.status()).toBe(202);
  const document = await upload.json();
  await expect.poll(async () => (await page.request.get(
    "/api/classroom/study/documents/" + document.id + "/pages/1",
  )).status()).toBe(200);
  await page.reload();
  await page.getByRole("button", { name: "Topics, saved visuals and generation" }).press("Enter");
  await page.getByLabel("Source type").selectOption("documents");
  await page.getByLabel("Source", { exact: true }).selectOption(document.id);
  await page.getByLabel("Focus question").fill("How do we explain voltage?");
  const accepted = page.waitForResponse((response) =>
    response.request().method() === "POST" && new URL(response.url()).pathname.endsWith("/visual-jobs"),
  );
  await page.getByRole("button", { name: "Generate visual" }).click();
  expect((await accepted).status()).toBe(202);
  await expect(page.getByRole("heading", { name: "Understand voltage" })).toBeVisible();
  await expect(page.getByText("<script>inert visual fixture</script>", { exact: true })).toBeVisible();
  await expect(page.getByText("Physics vectors", { exact: true })).toBeVisible();
  await expect(page.getByText("Electric field from (0, 0) to (3, 1)", { exact: true })).toBeVisible();
  await expect(page.getByRole("list", { name: "Geometry vertices" }).getByRole("listitem")).toHaveCount(3);
  await expect(page.getByText("Geometry diagram", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Visual-source.txt, page or slide 1" })).toBeVisible();
  await page.getByRole("button", { name: "Zoom in" }).click();
  await expect(page.getByLabel("Whiteboard zoom")).toHaveText("125%");
  const pan = page.getByRole("button", { name: "Pan right" });
  await pan.focus();
  const position = await page.evaluate(() => [window.scrollX, window.scrollY]);
  await pan.press("Enter");
  expect(await page.evaluate(() => [window.scrollX, window.scrollY])).toEqual(position);
  await expect.poll(() => page.getByRole("region", { name: "Visual whiteboard" })
    .evaluate((board) => board.scrollLeft)).toBeGreaterThan(0);
  await page.getByRole("button", { name: "Reset view" }).click();
  await expect(page.getByLabel("Whiteboard zoom")).toHaveText("100%");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);

  if (process.env.VISUAL_SCREENSHOTS) {
    await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/generated-visual-mobile.png", fullPage: true });
    await page.setViewportSize({ width: 1440, height: 1000 });
    await page.getByRole("region", { name: "Visual whiteboard" }).focus();
    await expect(page.getByRole("region", { name: "Visual whiteboard" })).toBeFocused();
    await page.screenshot({ path: process.env.VISUAL_SCREENSHOTS + "/whiteboard-diagrams-desktop.png", fullPage: true });
  }
  expect((await page.request.delete("/api/classroom/study/documents/" + document.id,
    { headers: { Origin: origin } })).status()).toBe(204);
  await page.reload();
  await page.getByRole("button", { name: "Topics, saved visuals and generation" }).press("Enter");
  await expect(page.getByText("No saved visuals yet.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Voltage visual", exact: true })).toHaveCount(0);


});
