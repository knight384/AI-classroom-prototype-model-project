import { expect, test } from "@playwright/test";

test("signed-out account and callback stay within the app", async ({ page, request }) => {
  await page.goto("/account");
  await expect(page).toHaveURL(/\/auth\/login$/);
  const callback = await request.get("/auth/callback/confirm?next=https://elsewhere.invalid", { maxRedirects: 0 });
  expect(callback.status()).toBe(303);
  expect(new URL(callback.headers().location, "http://localhost:3327").pathname).toBe("/auth/login");
  expect(callback.headers()["cache-control"]).toBe("private, no-store");
});

test("login validation, keyboard navigation, loading and sanitized error", async ({ page }) => {
  await page.goto("/auth/login");
  const email = page.getByRole("textbox", { name: "Email" });
  await email.focus();
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Password", { exact: true })).toBeFocused();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Space");
  await expect(page.getByLabel("Password", { exact: true })).toHaveAttribute("type", "text");
  await email.fill("invalid");
  await page.getByRole("button", { name: "Sign in" }).click();
  expect(await email.evaluate((input: HTMLInputElement) => input.validity.valid)).toBe(false);
  await email.fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("incorrect-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("button", { name: "Please wait…" })).toBeDisabled();
  await expect(page.locator("form").getByRole("alert")).toContainText("Unable to sign in");
  await expect(page.locator("form").getByRole("alert")).not.toContainText("Synthetic invalid credentials");
});

test("registration validates password and uses a generic confirmation state", async ({ page }) => {
  await page.goto("/auth/register");
  await page.getByLabel("Email").fill("learner@example.test");
  const password = page.getByLabel("Password", { exact: true });
  await password.fill("short");
  await page.getByRole("button", { name: "Create account" }).click();
  expect(await password.evaluate((input: HTMLInputElement) => input.validity.tooShort)).toBe(true);
  await password.fill("a-stronger-test-password");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("status")).toContainText("check your email");
});

test("verified browser session reaches account and can sign out", async ({ page }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/account$/);
  await expect(page.getByRole("status")).toContainText("learner account is active");
  await page.goto("/auth/login");
  await expect(page).toHaveURL(/\/account$/);
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/\/auth\/login$/);
  await page.goto("/account");
  await expect(page).toHaveURL(/\/auth\/login$/);
});

test("expired, nonrefreshable session cannot open the account", async ({ page }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-expired");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/auth\/login$/);
  await page.goto("/account");
  await expect(page).toHaveURL(/\/auth\/login$/);
});

test("same-browser recovery exchanges the PKCE code and resets the password", async ({ page }) => {
  await page.goto("/auth/reset");
  await expect(page.getByText("Your recovery session expired.")).toBeVisible();
  await page.goto("/auth/forgot");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByRole("button", { name: "Send reset link" }).click();
  await expect(page.getByRole("status")).toContainText("check your email");
  const cookies = await page.context().cookies();
  const flowId = cookies.map((cookie) => cookie.name.match(/-flow-([\w-]+)-code-verifier/)?.[1])
    .find(Boolean);
  expect(flowId).toBeTruthy();
  await page.goto(`/auth/callback/recovery?code=synthetic-email-code&sb_flow_id=${flowId}`);
  await expect(page).toHaveURL(/\/auth\/reset$/);
  await page.getByLabel("Password", { exact: true }).fill("new-synthetic-password");
  await page.getByRole("button", { name: "Set new password" }).click();
  await expect(page).toHaveURL(/\/account$/);
});

test("recovery keeps missing accounts generic and sanitizes provider pressure", async ({ page }) => {
  for (const alias of ["learner", "missing", "limited"]) {
    await page.goto("/auth/forgot");
    await page.getByLabel("Email").fill(alias + "@example.test");
    await page.getByRole("button", { name: "Send reset link" }).click();
    const form = page.locator("form");
    if (alias === "limited") {
      await expect(form.getByRole("alert")).toHaveText("Unable to send instructions right now. Try again later.");
    } else {
      await expect(form.getByRole("status")).toHaveText("If the account exists, check your email for a reset link.");
    }
    await expect(form).not.toContainText("Synthetic private mail detail");
  }
});
