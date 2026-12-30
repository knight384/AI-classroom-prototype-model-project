import { randomUUID } from "node:crypto";
import { expect, signIn, test } from "./learner";

test("guide follows workspace navigation and clears across accounts", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  await page.goto("/dashboard");
  await page.getByText("Choose guide").click();
  await page.getByRole("radio", { name: /Oren Pike/ }).check();
  await page.getByText("Apply").click();
  await page.getByRole("link", { name: "Browse topics" }).click();
  await expect(page.getByRole("heading", { name: "Choose a topic" })).toBeVisible();
  await expect(page.getByRole("button", { name: /Oren Pike/ })).toBeVisible();
  await page.getByText("Account menu").click();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByText("Account menu")).toHaveCount(0);
  await signIn(page, "integration+" + randomUUID() + "@example.test");
  await page.goto("/dashboard");
  await expect(page.getByText("Choose guide")).toBeVisible();
  await expect(page.getByText(/Oren Pike/)).toHaveCount(0);
});
