import { expect, test, type Page } from "@playwright/test";

async function login(page: Page) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
}

async function capture(page: Page, name: string) {
  const directory = process.env.WORKSPACE_SCREENSHOTS;
  if (directory) await page.screenshot({ path: directory + "/" + name + ".png", fullPage: true });
}

test("protected dashboard, desktop shell and persistent theme", async ({ page }) => {
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/auth\/login$/);
  await login(page);
  await page.goto("/dashboard");
  await expect(page.getByRole("heading", { name: "Learning dashboard" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Workspace", exact: true }).getByRole("link", { name: "Dashboard" })).toHaveAttribute("aria-current", "page");
  await expect(page.getByRole("link", { name: "View lesson" })).toBeVisible();
  await capture(page, "dashboard-desktop");
  await page.getByRole("button", { name: "Collapse sidebar" }).click();
  await expect(page.getByRole("button", { name: "Expand sidebar" })).toBeVisible();
  await page.getByRole("button", { name: "Expand sidebar" }).click();
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await capture(page, "dashboard-dark");
});

test("mobile drawer restores keyboard focus and the dashboard reflows", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page);
  await page.goto("/dashboard");
  await expect(page.getByRole("link", { name: "View lesson" })).toBeVisible();
  await capture(page, "dashboard-mobile");
  const menu = page.getByRole("button", { name: "Menu", exact: true });
  await menu.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog", { name: "Learning workspace" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(menu).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
});

test("exam navigation exposes one current destination after keyboard activation", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page);
  await page.goto("/exams");
  const menu = page.getByRole("button", { name: "Menu", exact: true });
  await menu.click();
  const nav = page.getByRole("navigation", { name: "Mobile workspace" });
  const exams = nav.getByRole("group", { name: "Exam preparation" });
  await expect(exams.getByRole("link", { name: "Goals and planner" })).toHaveAttribute("aria-current", "page");
  await exams.getByRole("link", { name: "Timed mock exams" }).focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/exams\/mock$/);
  await menu.click();
  await expect(nav.locator('[aria-current="page"]')).toHaveCount(1);
  await expect(exams.getByRole("link", { name: "Timed mock exams" })).toHaveAttribute("aria-current", "page");
  await capture(page, "mobile-navigation");
});

test("topics load, filter, start once and poll safe classroom content", async ({ page }) => {
  await login(page);
  let creates = 0;
  await page.route("**/api/classroom/lessons", async (route) => {
    if (route.request().method() === "POST") creates++;
    await route.continue();
  });
  await page.goto("/classroom");
  await expect(page.getByRole("button", { name: "Start Ohm's law" })).toBeVisible();
  await capture(page, "topic-selection");
  await page.getByRole("searchbox", { name: "Search topics" }).fill("missing");
  await expect(page.getByText("No topics match your search.")).toBeVisible();
  await capture(page, "empty-search");
  await page.getByRole("searchbox", { name: "Search topics" }).fill("ohm");
  await page.getByRole("button", { name: "Start Ohm's law" }).evaluate((button: HTMLButtonElement) => { button.click(); button.click(); });
  await expect(page).toHaveURL(/\/classroom\/[a-f0-9-]+$/);
  await expect(page.getByText("Your lesson is waiting for an available classroom worker.")).toBeVisible();
  await capture(page, "lesson-loading");
  await expect(page.getByRole("heading", { name: "Explanation" })).toBeVisible();
  await expect(page.getByText("<script>unsafe_fixture()</script>", { exact: true })).toBeVisible();
  expect(await page.locator("script").filter({ hasText: /^unsafe_fixture\(\)$/ }).count()).toBe(0);
  await expect(page.getByText("forbidden-fixture-key")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Practice assessment" })).toBeVisible();
  expect(creates).toBe(1);
  await capture(page, "classroom-content");
});

test("empty catalog, recoverable API failure and reduced motion", async ({ page }) => {
  await login(page);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.route("**/api/classroom/topics", async (route) => {
    await route.fulfill({ status: 200, json: [] });
  });
  // Playwright calls the most recently registered handler first.
  await page.route("**/api/classroom/topics", async (route) => {
    await route.fulfill({ status: 503, json: { code: "storage_unavailable" } });
  }, { times: 1 });
  await page.goto("/classroom");
  await expect(page.getByText("The classroom service is temporarily unavailable.", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Try again" }).click();
  await expect(page.getByText("No reviewed topics are currently available.")).toBeVisible();
  expect(await page.evaluate(() => matchMedia("(prefers-reduced-motion: reduce)").matches)).toBe(true);
});