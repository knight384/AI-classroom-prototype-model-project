import { expect, test } from "@playwright/test";

test("flashcard deck commands use the signed same-origin gateway", async ({ page }) => {
  const collection = "/api/classroom/study/decks";
  await page.goto("/auth/login");
  expect((await page.request.get(collection)).status()).toBe(401);
  await page.getByLabel("Email").fill("learner@example.test");
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();

  const origin = new URL(page.url()).origin;
  const headers = { Origin: origin, "Idempotency-Key": crypto.randomUUID() };
  const data = { title: "Circuit revision" };
  const foreign = await page.request.post(collection, {
    headers: { ...headers, Origin: "https://untrusted.invalid" }, data,
  });
  expect(foreign.status()).toBe(403);
  const created = await page.request.post(collection, { headers, data });
  expect(created.status()).toBe(201);
  const deck = await created.json();
  expect(deck).toMatchObject(data);
  const replay = await page.request.post(collection, { headers, data });
  expect(await replay.json()).toEqual(deck);
  const resource = collection + "/" + deck.id;
  const renamed = await page.request.post(resource + "/title", {
    headers: { Origin: origin, "Idempotency-Key": crypto.randomUUID() },
    data: { title: "Voltage revision" },
  });
  expect(renamed.status()).toBe(200);
  expect(await renamed.json()).toMatchObject({ id: deck.id, title: "Voltage revision" });
  expect((await page.request.delete(resource, { headers: { Origin: origin } })).status()).toBe(204);
  const list = await page.request.get(collection);
  expect(list.status()).toBe(200);
  expect(await list.json()).toEqual([]);
  expect((await page.request.post(collection, { headers, data })).status()).toBe(404);
});
