import { expect, test, type Page } from "@playwright/test";

async function login(page: Page) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
}

const historyRead = /\/api\/classroom\/lessons\?/;
async function shot(page: Page, name: string) {
  if (process.env.DASH_SHOTS) await page.screenshot({
    path: process.env.DASH_SHOTS + "/" + name + ".png", fullPage: name !== "drawer",
    mask: [page.getByText(/Signed in as/)],
  });
}

test.use({ viewport: { width: 1440, height: 900 }, colorScheme: "light" });

test("bounded activity resumes the newest ready practice exactly once without creating", async ({ page }) => {
  await login(page);
  await page.goto("/classroom");
  await page.getByRole("button", { name: /Start Ohm/ }).click();
  const practice = page.getByRole("heading", { name: "Practice assessment" });
  await expect(practice).toBeVisible();
  const url = page.url();
  const id = url.split("/").pop();
  const writes: string[] = [];
  page.on("request", request => {
    if (request.method() === "POST" && request.url().includes("/api/classroom/")) writes.push(request.url());
  });
  const items = ["completed", "awaiting_answers", "awaiting_answers", "failed", "awaiting_answers"].map((status, index) => ({
    lesson_id: index === 1 || index === 2 ? id : crypto.randomUUID(), status,
    topic_id: index === 1 || index === 2 ? "ohms-law" : "electric-power",
    created_at: "2026-11-2" + (9 - index) + "T11:00:00Z",
  }));
  await page.route(historyRead, async route => {
    expect(new URL(route.request().url()).searchParams.get("limit")).toBe("5");
    await route.fulfill({ json: { items, next_cursor: "more" } });
  });
  await page.goto("/dashboard");
  const resume = page.getByRole("link", { name: "Continue learning" });
  await expect(resume).toHaveAttribute("href", "/classroom/" + id);
  await expect(page.locator('main a[href="/classroom/' + id + '"]')).toHaveCount(1);
  await expect(page.getByRole("link", { name: "View lesson" })).toHaveAttribute("href", "/classroom/" + items[0].lesson_id);
  await expect(page.getByRole("link", { name: "Check recovery" })).toBeVisible();
  await expect(page.locator("main")).not.toContainText(/streak|%|hours studied|cards due/i);
  await shot(page, "activity");
  await resume.press("Enter");
  await expect(page).toHaveURL(url);
  await expect(practice).toBeVisible();
  await page.reload();
  await expect(practice).toBeVisible();
  await page.goBack();
  await expect(resume).toBeVisible();
  await page.goForward();
  await expect(practice).toBeVisible();
  expect(writes).toEqual([]);
});

test("history failure leaves starts usable and retry refreshes only history", async ({ page }) => {
  await login(page);
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  let reads = 0;
  let topics = 0;
  page.on("request", request => { if (request.url().endsWith("/api/classroom/topics")) topics++; });
  await page.route(historyRead, async route => {
    if (++reads === 1) {
      await gate;
      await route.fulfill({ status: 503, json: {} });
    } else await route.fulfill({ json: { items: [], next_cursor: null } });
  });
  await page.goto("/dashboard");
  await expect(page.getByRole("button", { name: /Start Ohm/ })).toBeEnabled();
  await expect(page.getByText("Loading recent lessons…")).toBeVisible();
  await shot(page, "loading");
  release();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("unavailable");
  await expect(page.getByText("No lessons yet.")).toHaveCount(0);
  await shot(page, "failure");
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByText("No lessons yet.")).toBeVisible();
  expect(topics).toBe(1);
  await shot(page, "empty-after-retry");
  await page.getByRole("link", { name: "Browse topics" }).click();
  await expect(page).toHaveURL(/\/classroom$/);
});

test("catalog retry preserves history and obsolete reads cannot repopulate a new view", async ({ page }) => {
  await login(page);
  let reads = 0;
  await page.route("**/api/classroom/topics", route => route.fulfill({ status: 503, json: {} }), { times: 1 });
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  await page.route(historyRead, async route => {
    if (++reads === 2) await gate;
    if (reads === 3) await route.fulfill({ json: { items: [], next_cursor: null } });
    else await route.continue();
  });
  await page.goto("/dashboard");
  await expect(page.getByRole("link", { name: "View lesson" })).toBeVisible();
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByRole("button", { name: /Start Ohm/ })).toBeEnabled();
  expect(reads).toBe(1);
  await page.reload();
  await expect.poll(() => reads).toBe(2);
  const aborted = page.waitForEvent("requestfailed", r => historyRead.test(r.url()));
  await page.getByRole("navigation").getByRole("link", { name: "Classroom" }).click();
  await expect(page).toHaveURL(/\/classroom$/);
  await aborted;
  release();
  await page.goBack();
  await expect(page.getByText("No lessons yet.")).toBeVisible();
});

test("dashboard guide, preferences and mobile destinations remain reachable", async ({ page }) => {
  await login(page);
  await page.getByText("Account menu", { exact: true }).click();
  await expect(page.getByLabel("Theme")).toBeVisible();
  await expect(page.getByText("Signed in as learner@example.test")).toBeVisible();
  await shot(page, "account");
  await page.goto("/dashboard");
  await expect(page.getByRole("link", { name: "View lesson" })).toBeVisible();
  await shot(page, "desktop");
  await page.getByText("Choose guide").click();
  await expect(page.getByRole("radio").first()).toBeVisible();
  await shot(page, "guide");
  await page.keyboard.press("Escape");
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("link", { name: "Browse topics" })).toHaveCSS("background-color", "rgb(255, 157, 170)");
  await shot(page, "dark");
  for (const width of [820, 390, 320]) {
    await page.setViewportSize({ width, height: 844 });
    if (width === 320) await page.evaluate(() => { document.documentElement.style.fontSize = "200%"; });
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    await shot(page, "width-" + width);
  }
  await page.reload();
  const menu = page.getByRole("button", { name: "Menu", exact: true });
  await menu.press("Enter");
  const dialog = page.getByRole("dialog");
  await page.keyboard.press("Tab");
  await expect(dialog.getByRole("link", { name: "Dashboard" })).toBeFocused();
  await shot(page, "drawer");
  await dialog.getByRole("link", { name: "Account" }).press("Enter");
  await expect(page).toHaveURL(/\/account$/);
  await expect(dialog).toBeHidden();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
});

test("readiness stays secondary to sign-in", async ({ page }) => {
  await page.goto("/");
  const status = page.getByRole("region", { name: "Backend connection" });
  await expect(status).toContainText("Connected");
  await expect(page.getByRole("link", { name: "Sign in" })).toHaveAttribute("href", "/auth/login");
  expect(await status.evaluate(element => element.clientHeight)).toBeLessThan(100);
  await shot(page, "landing");
});
