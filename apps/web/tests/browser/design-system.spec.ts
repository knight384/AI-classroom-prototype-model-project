import { expect, test, type Page } from "@playwright/test";

async function enter(page: Page) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).press("Enter");
  await expect(page).toHaveURL(/\/account$/);
}

for (const colorScheme of ["light", "dark"] as const) {
  test(`field edges, focus and paper contrast in ${colorScheme}`, async ({ page }) => {
    await page.emulateMedia({ colorScheme, reducedMotion: "reduce" });
    await page.goto("/auth/login");
    const field = page.getByLabel("Email");
    await page.keyboard.press("Tab");
    await page.keyboard.press("Tab");
    await expect(field).toBeFocused();
    await expect(field).toHaveCSS("outline-width", "3px");
    await expect(page.getByRole("button", { name: "Sign in" })).toHaveCSS("transition-duration", "0s");
    const ratios = await field.evaluate(el => {
      const css = getComputedStyle(el);
      const paper = getComputedStyle(el.closest("[data-slot]")!).backgroundColor;
      function lum(color: string) {
        const [r, g, b] = color.match(/\d+/g)!.map(Number).map(v => v / 255)
          .map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
        return .2126 * r + .7152 * g + .0722 * b;
      }
      return [css.borderTopColor, css.outlineColor, css.color].map(color => {
        const a = lum(color), b = lum(paper);
        return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
      });
    });
    ratios.forEach((ratio, i) => expect(ratio).toBeGreaterThanOrEqual(i === 2 ? 4.5 : 3));
  });
}

test("account dismissal and preference reset preserve keyboard focus", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "light" });
  await enter(page);
  await page.goto("/dashboard");
  const disclosure = page.getByText("Account menu", { exact: true });
  await disclosure.press("Enter");
  await page.getByLabel("Theme").selectOption("dark");
  await page.keyboard.press("Escape");
  await expect(disclosure).toBeFocused();
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await disclosure.click();
  await page.getByLabel("Theme").selectOption("system");
  await page.reload();
  await expect(page.locator("html")).not.toHaveAttribute("data-theme");
  await expect(page.locator("body")).toHaveCSS("background-color", "rgb(249, 247, 243)");
});

test("doubled text keeps workspace controls inside a 320px viewport", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await enter(page);
  for (const path of ["/dashboard", "/classroom", "/visuals", "/exams"]) {
    await page.goto(path);
    await expect(page.locator("main h1").first()).toBeVisible();
    await page.evaluate(() => { document.documentElement.style.fontSize = "200%"; });
    expect(await page.evaluate(() => document.documentElement.scrollWidth), path).toBe(320);
    await page.getByText("Account menu", { exact: true }).click();
    await expect(page.getByLabel("Theme")).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth), path).toBe(320);
  }
});

test("guide pagination keeps keyboard focus at enlarged text and short heights", async ({page}) => {
  await enter(page);
  await page.goto("/dashboard");
  const trigger = page.getByRole("button",{name:"Choose guide"});
  for (const [width,height] of [[320,640],[844,390]]) {
    await page.setViewportSize({width,height});
    await page.addStyleTag({content:"html {font-size:200% !important}"});
    await trigger.press("Enter");
    const dialog = page.getByRole("dialog");
    await expect(dialog.getByRole("heading")).toBeFocused();
    await page.keyboard.press("Tab");
    await expect(dialog.getByLabel("Search guides")).toBeFocused();
    await expect(dialog.getByRole("radio")).toHaveCount(6);
    await dialog.getByRole("button",{name:"Next"}).press("Enter");
    const result = dialog.getByRole("radio",{name:/Ivo Dune/});
    await expect(result).toBeFocused();
    await expect(result).toBeInViewport();
    expect(await dialog.evaluate(el=>el.scrollWidth <= el.clientWidth)).toBe(true);
    await page.keyboard.press("Space");
    await expect(result).toBeChecked();
    await page.keyboard.press("Escape");
    await expect(trigger).toBeFocused();
    await expect(trigger).toHaveAccessibleName("Choose guide");
  }
});
