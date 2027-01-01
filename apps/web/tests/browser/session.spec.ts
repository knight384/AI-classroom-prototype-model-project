import { expect, test, type Page } from "@playwright/test";
import { ambiguousCookies, authConfig } from "../../src/lib/supabase";
import { classroomReturnPath, isSameOrigin } from "../../src/lib/auth-policy";

async function login(page: Page, email = "learner@example.test") {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
}

async function recovery(page: Page, code: string) {
  await page.goto("/auth/forgot");
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByRole("button", { name: "Send reset link" }).click();
  await expect(page.getByRole("status")).toContainText("check your email");
  const flow = (await page.context().cookies()).map(c => c.name.match(/-flow-([\w-]+)-code-verifier/)?.[1]).find(Boolean);
  if (!flow) throw Error("Missing PKCE flow");
  const path = "/auth/callback/recovery?code=" + code + "&sb_flow_id=" + flow;
  await page.goto(path);
  return path;
}

test("trusted origin, cookie conflicts and release transport", async ({ request, baseURL }) => {
  for (const source of [null, "null", "bad", baseURL + "/", "https://elsewhere.invalid"]) {
    expect(isSameOrigin(source, baseURL!)).toBe(false);
    const res = await request.post("/api/classroom/lessons", { headers: {
      ...(source ? { Origin: source } : {}), "X-Forwarded-Host": new URL(baseURL!).host,
    } });
    expect(res.status()).toBe(403);
  }
  expect(ambiguousCookies("classroom-session=a; classroom-session=b")).toBe(true);
  expect(ambiguousCookies("sb-test-auth-token.0=a; sb-test-auth-token.1=b")).toBe(false);
  for (const raw of [
    "sb-test-auth-token=one; sb-test-auth-token.0=two",
    "sb-test-auth-token.1=only", "sb-test-auth-token.a=bad",
    "classroom-session", "classroom-password-recovery=a; classroom-password-recovery=b",
  ]) expect(ambiguousCookies(raw)).toBe(true);
  for (const path of ["//foreign.invalid", "/exams/mock?next=//foreign.invalid", "https://foreign.invalid"]) {
    expect(classroomReturnPath(path)).toBeUndefined();
  }
  const previous = process.env;
  try {
    process.env = { ...previous, NEXT_PUBLIC_SUPABASE_URL: "https://auth.classroom.invalid",
      NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: "sb_publishable_browser_test", APP_ENV: "production",
      AUTH_APP_ORIGIN: "http://localhost:3327" };
    expect(Boolean(authConfig())).toBe(false);
    process.env.AUTH_APP_ORIGIN = "https://classroom.invalid";
    expect(authConfig()?.secure).toBe(true);
  } finally { process.env = previous; }
});

test("recovery requires fresh intent and rejects invalid callback purposes", async ({ page, request }) => {
  for (const purpose of ["other", "confirm?code=a&code=b", "recovery?code=a&sb_flow_id=bad"]) {
    const response = await request.get("/auth/callback/" + purpose, { maxRedirects: 0 });
    expect(response.headers().location).toContain("/auth/login?notice=expired");
  }
  for (const code of ["synthetic-old-code", "synthetic-wrong-intent"]) {
    await recovery(page, code);
    await expect(page).toHaveURL(/login\?notice=expired/);
    expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
  }
});

test("reset session is isolated and a changed recovery subject cannot complete", async ({ page, context }) => {
  const path = await recovery(page, "synthetic-email-code");
  await expect(page).toHaveURL(/\/auth\/reset$/);
  expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
  const marker = (await context.cookies()).find(c => c.name === "classroom-password-recovery");
  if (!marker) throw Error("Missing binding");
  await context.addCookies([{ ...marker, value: "other." + marker.value.split(".").slice(1).join(".") }]);
  await page.getByLabel("Password", { exact: true }).fill("new-synthetic-password");
  await page.getByRole("button", { name: "Set new password" }).click();
  await expect(page.getByRole("main").getByRole("alert")).toContainText("expired");
  await page.goto(path);
  await expect(page).toHaveURL(/login\?notice=expired/);
  await login(page);
  await page.goto("/auth/reset");
  await expect(page.getByRole("main").getByRole("alert")).toContainText("expired");
});

test("concurrent refresh responses stay in their original login generation", async ({ page, context }) => {
  await login(page);
  const cookies = await context.cookies();
  const cookie = cookies.find(c => c.name.endsWith("-auth-token"));
  if (!cookie || !cookie.value.startsWith("base64-")) throw Error("Missing synthetic session");
  expect(cookie.httpOnly && cookie.sameSite === "Lax" && cookie.path === "/").toBe(true);
  expect(await page.evaluate(() => document.cookie.includes("auth-token"))).toBe(false);
  const data = JSON.parse(Buffer.from(cookie.value.slice(7), "base64url").toString());
  data.expires_at = 1;
  await context.addCookies([{ ...cookie, value: "base64-" + Buffer.from(JSON.stringify(data)).toString("base64url") }]);
  const start = Date.now();
  const responses = await Promise.all([1,2].map(() => page.request.get("/api/classroom/topics")));
  console.log("Synthetic concurrent refresh pair ms", Date.now() - start);
  for (const response of responses) {
    expect(response.status()).toBe(200);
    expect(response.headers()["cache-control"]).toContain("no-store");
    expect(Boolean(response.headers()["set-cookie"])).toBe(true);
  }
  const late = (await context.cookies()).filter(c => c.name === cookie.name);
  expect(late.length).toBe(1);
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/auth\/login$/);
  // Simulate the browser applying a delayed Set-Cookie after logout.
  await context.addCookies(late);
  expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
  await login(page);
  await context.addCookies(late);
  const active = (await context.cookies()).find(c => c.name === "classroom-session");
  expect(Boolean(active && !cookie.name.startsWith(active.value.slice(7)))).toBe(true);
  expect((await page.request.get("/api/classroom/topics")).status()).toBe(200);
});

test("a provider outage at sign-out still clears local access", async ({ page }) => {
  await login(page, "logout-failure@example.test");
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByText(/could not confirm session revocation/)).toBeVisible();
  expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
});

test("proposed privileged assurance contract, synthetic only", () => {
  // No privileged routes exist. This models required inputs, never grants access.
  const eligible = (operator: boolean, verified: boolean, assurance?: string) =>
    operator && verified && assurance === "aal2";
  expect(eligible(false, true, "aal2")).toBe(false);
  expect(eligible(true, true, "aal1")).toBe(false);
  expect(eligible(true, false, "aal2")).toBe(false);
  expect(eligible(true, true)).toBe(false);
  expect(eligible(true, true, "aal2")).toBe(true);
});

test("reset routing cannot be promoted by changing only the selector", async ({ page, context }) => {
  await recovery(page, "synthetic-email-code");
  await expect(page).toHaveURL(/\/auth\/reset$/);
  const selector = (await context.cookies()).find(c => c.name === "classroom-session");
  if (!selector?.value.startsWith("reset-")) throw Error("Missing recovery selector");
  await context.addCookies([{ ...selector, value: selector.value.replace(/^reset-/, "active-") }]);
  expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
});

test("an ordinary namespace cannot authorize a copied recovery bearer", async ({ page, context }) => {
  await recovery(page, "synthetic-email-code");
  const cookies = await context.cookies();
  const selector = cookies.find(c => c.name === "classroom-session");
  const token = cookies.find(c => c.name.startsWith("reset-") && c.name.endsWith("-auth-token"));
  if (!selector || !token) throw Error("Missing reset state");
  await context.addCookies([
    { ...selector, value: selector.value.replace(/^reset-/, "active-") },
    { ...token, name: token.name.slice(6) },
  ]);
  expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
  await page.goto("/account");
  await expect(page).toHaveURL(/\/auth\/login/);
});

test("successful reset replaces the proof and consumes the recovery flow", async ({ page, context }) => {
  const path = await recovery(page, "synthetic-email-code");
  await page.getByLabel("Password", { exact: true }).fill("new-synthetic-password");
  await page.getByRole("button", { name: "Set new password" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  const remaining = await context.cookies();
  expect(remaining.some(c => c.name.startsWith("reset-") || c.name === "classroom-password-recovery")).toBe(false);
  expect(remaining.some(c => c.name === "classroom-session" && c.value.startsWith("active-"))).toBe(true);
  const replay = await page.request.get(path, { maxRedirects: 0 });
  expect(replay.headers().location).toContain("notice=expired");
});

test("selector alone, unknown and malformed selectors fail closed across repeated logins", async ({ page, context }) => {
  for (let i = 0; i < 3; ++i) {
    await login(page);
    const cookies = await context.cookies();
    const selector = cookies.find(c => c.name === "classroom-session");
    if (!selector) throw Error("Missing selector");
    expect(cookies.filter(c => c.name.endsWith("-auth-token")).length).toBe(1);
    for (const value of ["active-invalid", "active-" + crypto.randomUUID()]) {
      await context.addCookies([{ ...selector, value }]);
      expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
    }
    await context.addCookies([selector]);
    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(page).toHaveURL(/auth\/login$/);
    expect((await context.cookies()).some(c => c.name.endsWith("-auth-token"))).toBe(false);
    await context.addCookies([selector]);
    expect((await page.request.get("/api/classroom/topics")).status()).toBe(401);
  }
});
