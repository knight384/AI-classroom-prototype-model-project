import { expect, test, type Page } from "@playwright/test";

async function open(page: Page) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
  await page.goto("/classroom");
}

async function shot(page: Page, name: string) {
  if (process.env.GUIDE_SHOTS) await page.screenshot({ path: process.env.GUIDE_SHOTS + "/" + name + ".png" });
}

for (const width of [1440, 768, 320]) {
  test("guide preview and reset " + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await open(page);
    const trigger = page.getByRole("button", { name: "Choose guide" });
    await trigger.press("Enter");
    const dialog = page.getByRole("dialog");
    await expect(dialog.getByRole("radio")).toHaveCount(6);
    await shot(page, "catalog-" + width);
    await dialog.getByRole("button", { name: "Next" }).click();
    await expect(dialog.getByRole("radio", { name: /Ivo Dune/ })).toBeVisible();
    await dialog.getByLabel("Search guides").fill("Tavi");
    await dialog.getByRole("radio").press("Space");
    await expect(dialog.getByRole("status")).toContainText("Tavi Reed");
    await page.emulateMedia({ colorScheme: "dark" });
    await shot(page, "preview-" + width);
    expect(await dialog.evaluate(el => el.scrollWidth <= el.clientWidth)).toBeTruthy();
    await dialog.getByText("Cancel").click();
    await expect(trigger).toBeFocused();
    await trigger.click();
    await dialog.getByLabel("Teaching style").selectOption("Patient Mentor");
    await dialog.getByRole("radio").check();
    await dialog.getByText("Apply").click();
    const applied = page.getByRole("button", { name: /Guide · Luma/ });
    await expect(applied).toBeFocused();
    await shot(page, "applied-" + width);
    await applied.click();
    await dialog.getByText("Restore default").click();
    await expect(trigger).toBeFocused();
    await shot(page, "reset-" + width);
  });
}

test("catalog integrity failure keeps classroom accessible", async ({ page }) => {
  await page.addInitScript(() => {
    const digest = crypto.subtle.digest.bind(crypto.subtle);
    crypto.subtle.digest = (alg, data) => new TextDecoder().decode(data).includes("nera-vale")
      ? Promise.resolve(new ArrayBuffer(32)) : digest(alg, data);
  });
  await open(page);
  await page.getByText("Choose guide").click();
  await expect(page.getByRole("dialog").getByText(/Guides unavailable/)).toBeVisible();
  await expect(page.getByText("Apply")).toBeDisabled();
  await shot(page, "fallback");
  await page.keyboard.press("Escape");
  await expect(page.getByText("Choose guide")).toBeFocused();
});

test("presentation leaves the assessment draft and commands intact", async ({ page }) => {
  await open(page);
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  await expect(page.getByRole("heading", { name: "Practice assessment" })).toBeVisible();
  const answer = page.getByRole("radio").first();
  await answer.check();
  const url = page.url();
  const mutations: string[] = [];
  page.on("request", request => { if (request.method() === "POST") mutations.push(request.method()); });
  await page.getByText("Choose guide").click();
  await page.getByRole("radio", { name: /Kit Fen/ }).check();
  await page.getByText("Apply").click();
  await expect(answer).toBeChecked();
  await expect(page.getByText("Kit Fen (AI)").first()).toBeVisible();
  await expect(page).toHaveURL(url);
  expect(mutations).toEqual([]);
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot(page, "classroom");
  await page.getByText("Account menu").click();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByText("Choose guide")).toHaveCount(0);
  await open(page);
  await expect(page.getByText("Choose guide")).toBeVisible();
});

test("a pending lesson keeps canonical speakers across two presentation changes", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 844 });
  await page.emulateMedia({ colorScheme: "dark", reducedMotion: "reduce" });
  await open(page);
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  await page.route("**/api/classroom/lessons/*", async route => {
    await gate;
    await route.continue();
  }, { times: 1 });
  await page.getByRole("button", { name: "Start Ohm's law" }).click();
  const line = page.locator("main header [data-guide-state]");
  const requests: string[] = [];
  try {
    await expect(page.getByText("Loading lesson…")).toBeVisible();
    page.on("request", r => {
      if (r.method() === "POST" || r.url().includes("/study/documents")) requests.push(r.method());
    });
    for (const name of ["Nera Vale", "Kit Fen"]) {
      await page.locator(".guide-trigger").press("Enter");
      const dialog = page.getByRole("dialog");
      await dialog.getByRole("radio", { name: new RegExp(name) }).check();
      await dialog.getByRole("button", { name: "Apply" }).press("Enter");
      await expect(line).toContainText(name);
      await expect(line).toHaveAttribute("data-guide-state", "pending");
    }
    await shot(page, "pending-switch");
  } finally {
    release();
  }
  await expect(line).toHaveAttribute("data-guide-state", "idle");
  await expect(line).toContainText("Kit Fen");
  await expect(page.locator('[data-agent-role="teacher"]').first()).toHaveText("Teacher");
  await expect(page.locator('[data-agent-role="quiz"]')).toHaveText("Quiz Master");
  await expect(page.locator("main")).not.toContainText("Nera Vale");
  expect(requests).toEqual([]);
  await shot(page, "mobile-ready");
});

test("all original guides support keyboard preview and filtered-out choices cannot apply", async ({page}) => {
  await page.setViewportSize({width:320,height:640});
  await open(page);
  const trigger = page.locator(".guide-trigger");
  await trigger.press("Enter");
  const dialog = page.getByRole("dialog");
  const search = dialog.getByLabel("Search guides");
  const apply = dialog.getByRole("button",{name:"Apply"});
  for (const name of ["Nera Vale","Tavi Reed","Oren Pike","Luma Crest","Kit Fen","Sera Holt","Ivo Dune"]) {
    await search.fill(name);
    await expect(apply).toBeDisabled();
    await search.press("Tab");
    await page.keyboard.press("Tab");
    const option = dialog.getByRole("radio",{name:new RegExp(name)});
    await expect(option).toBeFocused();
    await page.keyboard.press("Space");
    await expect(option).toBeChecked();
    await expect(dialog.getByRole("status")).toContainText(name);
    await expect(apply).toBeEnabled();
  }
  await search.fill("nonexistent");
  await expect(apply).toBeDisabled();
  // Chromium consumes Escape to clear a populated native search field.
  await page.keyboard.press("Escape");
  await expect(search).toHaveValue("");
  await expect(dialog).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await expect(trigger).toHaveAccessibleName("Choose guide");
});
