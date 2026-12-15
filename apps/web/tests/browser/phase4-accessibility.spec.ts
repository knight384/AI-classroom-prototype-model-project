import { expect, test } from "@playwright/test";

test("320px keyboard path with reduced motion and a named workspace", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 700 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/auth/login");
  const email = page.getByLabel("Email");
  await email.fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).press("Enter");
  await expect(page).toHaveURL(/\/account$/);
  await page.goto("/dashboard");
  await expect(page.getByRole("main")).toHaveCount(1);
  await expect(page.getByRole("heading", { name: "Learning dashboard", level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: "View lesson" })).toBeVisible();
  const menu = page.getByRole("button", { name: "Menu", exact: true });
  await menu.press("Enter");
  const dialog = page.getByRole("dialog", { name: "Learning workspace" });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByRole("link", { name: "Dashboard" })).toHaveAttribute("aria-current", "page");
  await page.keyboard.press("Tab");
  await expect.poll(() => dialog.evaluate(el => el.contains(document.activeElement))).toBe(true);
  await page.keyboard.press("Escape");
  await expect(menu).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});

for (const colorScheme of ["light", "dark"] as const) {
  test(`primary text token contrast in ${colorScheme} mode`, async ({ page }) => {
    await page.emulateMedia({ colorScheme });
    await page.goto("/auth/login");
    await expect(page.getByLabel("Email")).toBeVisible();
    const ratios = await page.evaluate(() => {
      const style = getComputedStyle(document.documentElement);
      function luminance(token: string) {
        const hex = style.getPropertyValue("--" + token).trim();
        if (!/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(hex)) throw new Error(token);
        const rgb = hex.length === 4 ? hex.slice(1).split("").map(c => c + c) : hex.slice(1).match(/../g)!;
        const [r, g, b] = rgb.map(c => parseInt(c, 16) / 255)
          .map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
        return 0.2126 * r + 0.7152 * g + 0.0722 * b;
      }
      return [["foreground", "background"], ["muted", "card"], ["primary-foreground", "primary"],
        ["ai", "ai-surface"]].map(([text, surface]) => {
          const a = luminance(text), b = luminance(surface);
          return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        });
    });
    for (const ratio of ratios) expect(ratio).toBeGreaterThanOrEqual(4.5);
  });
}
