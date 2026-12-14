import { observeDrill } from "./drill-evidence";
import { randomUUID } from "node:crypto";
import { expect, test as base, type Browser, type Page } from "@playwright/test";

const decks = "/api/classroom/study/decks";

export async function signIn(page: Page, email: string) {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
}

export async function withDisposableLearner(
  browser: Browser, baseURL: string | undefined, scenario: (email: string) => Promise<void>,
) {
  if (!baseURL || new URL(baseURL).hostname !== "127.0.0.1") {
    throw new Error("Integration learners require the disposable loopback environment.");
  }
  const email = "integration+" + randomUUID() + "@example.test";
  try {
    await scenario(email);
  } finally {
    const context = await browser.newContext({ baseURL });
    try {
      const page = await context.newPage();
      await signIn(page, email);
      const response = await page.request.get(decks);
      expect(response.status()).toBe(200);
      const owned = await response.json() as { id: string }[];
      for (const { id } of owned) {
        expect((await page.request.delete(decks + "/" + id, {
          headers: { Origin: new URL(baseURL).origin },
        })).status()).toBe(204);
      }
    } finally {
      await context.close();
    }
  }
}

export const test = base.extend<{ learnerEmail: string; drillEvidence: void }>({
  drillEvidence: [async ({ page }, runTest, info) => {
    const folder = process.env.DRILL_EVIDENCE;
    const finish = folder ? observeDrill(page, info, folder) : null;
    try { await runTest(); } finally { await finish?.(); }
  }, { auto: !!process.env.DRILL_EVIDENCE }],
  learnerEmail: async ({ browser, baseURL }, runTest) => withDisposableLearner(browser, baseURL, runTest),
});

export { expect };
