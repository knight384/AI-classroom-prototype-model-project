import { expect, signIn, test, withDisposableLearner } from "./learner";

test("flashcard deck commands use the signed same-origin gateway", async ({ page, learnerEmail }) => {
  const collection = "/api/classroom/study/decks";
  await page.goto("/auth/login");
  expect((await page.request.get(collection)).status()).toBe(401);
  await page.getByLabel("Email").fill(learnerEmail);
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


test("manual flashcards can be reopened, searched, edited and removed on mobile", async ({ page, learnerEmail }) => {
  await page.goto("/flashcards");
  await expect(page).toHaveURL(/\/auth\/login$/);
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/flashcards");
  const shots = process.env.FLASHCARD_SCREENSHOTS;
  await expect(page.getByText("No decks yet.")).toBeVisible();
  if (shots) await page.screenshot({ path: shots + "/empty.png", fullPage: true });
  await page.getByLabel("New deck name").fill("Ohm's law practice");
  await page.getByRole("button", { name: "Create deck" }).click();
  await page.getByLabel("Card type").selectOption("cloze");
  await page.getByLabel("Prompt", { exact: true }).fill("Voltage measures [...].");
  await page.getByLabel("Answer", { exact: true }).fill("potential difference");
  if (shots) await page.screenshot({ path: shots + "/create.png", fullPage: true });
  await page.getByRole("button", { name: "Add card", exact: true }).click();
  await expect(page.getByText("Card added.")).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Ohm's law practice", exact: true }).click();
  if (shots) {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.screenshot({ path: shots + "/library.png", fullPage: true });
    await page.setViewportSize({ width: 390, height: 844 });
  }
  await page.getByRole("button", { name: "Start spaced review" }).press("Enter");
  const session = page.getByRole("region", { name: "Spaced review" });
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio", { name: /Luma Crest/ }).check();
  await page.getByRole("dialog").getByRole("button", { name: "Apply" }).click();
  await expect(page.locator(".guide-trigger")).toBeFocused();
  await expect(session.locator('[data-guide-state="questioning"]')).toContainText("Luma Crest");
  await expect(session.getByText("potential difference", { exact: true })).toHaveCount(0);
  if (shots) await session.screenshot({ path: shots + "/question.png" });
  await page.getByRole("button", { name: "Show review answer" }).press("Enter");
  await expect(session.getByText("Answer revealed")).toBeFocused();
  const ratings = page.getByRole("region", { name: "Recall rating" });
  await expect(ratings).toBeVisible();
  await expect(session.locator('[data-guide-state="reviewing"]')).toContainText("Luma Crest");
  if (process.env.FLASHCARD_SCREENSHOTS) {
    await page.screenshot({ path: process.env.FLASHCARD_SCREENSHOTS + "/spaced-review-mobile.png", fullPage: true });
  }
  let votes = 0;
  page.on("request", (request) => {
    if (request.method() === "POST" && request.url().endsWith("/review")) votes++;
  });
  await ratings.getByRole("button", { name: "Good" }).press("Enter");
  await page.keyboard.press("Enter");
  await expect(session.getByText(/Review complete/)).toBeVisible();
  expect(votes).toBe(1);
  if (shots) await session.screenshot({ path: shots + "/complete.png" });
  await expect(page.getByText(/Review saved. Next due/)).toBeVisible();
  await page.reload();
  await page.getByRole("button", { name: "Ohm's law practice", exact: true }).click();
  await expect(page.getByText("0 cards due now")).toBeVisible();
  const revision = page.getByRole("region", { name: "Revision centre" });
  await revision.getByText("Review history", { exact: true }).click();
  await expect(revision.getByText("Good", { exact: false })).toBeVisible();
  if (process.env.FLASHCARD_SCREENSHOTS) {
    await revision.screenshot({ path: process.env.FLASHCARD_SCREENSHOTS + "/revision-centre-mobile.png" });
  }
  const reveal = page.getByText("Reveal answer", { exact: true });
  await expect(page.getByText("potential difference", { exact: true })).toBeHidden();
  await reveal.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText("potential difference", { exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  if (process.env.FLASHCARD_SCREENSHOTS) {
    await page.screenshot({ path: process.env.FLASHCARD_SCREENSHOTS + "/cloze-deck-mobile.png", fullPage: true });
  }
  await page.getByLabel("Search cards").fill("resistor");
  await expect(page.getByText("No cards match your search.")).toBeVisible();
  await page.getByLabel("Search cards").clear();
  await page.getByRole("button", { name: "Edit card" }).click();
  await expect(page.getByLabel("Prompt", { exact: true })).toBeFocused();
  await page.getByLabel("Card type").selectOption("formula");
  await page.getByLabel("Prompt", { exact: true }).fill("Ohm's law formula");
  await page.getByLabel("Formula or explanation").fill("V = I × R");
  await page.getByRole("button", { name: "Save card" }).click();
  await expect(page.getByText("Card updated.")).toBeVisible();
  await expect(revision.getByText(/Previous card version/)).toBeVisible();
  await expect(page.getByText("Ohm's law formula", { exact: true })).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete card" }).click();
  await expect(page.getByText("No cards in this deck yet.")).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete deck" }).click();
  await expect(page.getByText("No decks yet.")).toBeVisible();
});


test("generated flashcards stay private drafts until an explicit decision", async ({ page, learnerEmail }) => {
  await page.goto("/auth/login");
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/flashcards");
  await page.getByLabel("New deck name").fill("Generated practice");
  await page.getByRole("button", { name: "Create deck" }).click();
  await page.getByLabel("Source", { exact: true }).selectOption("ohms-law");
  await page.getByRole("button", { name: "Generate drafts" }).click();
  await expect(page.getByLabel("Draft prompt")).toHaveCount(2);
  await expect(page.getByText("No cards in this deck yet.")).toBeVisible();

  await page.reload();
  await page.getByRole("button", { name: "Generated practice", exact: true }).click();
  await expect(page.getByLabel("Draft prompt")).toHaveCount(2);
  if (process.env.FLASHCARD_SCREENSHOTS) {
    await page.screenshot({ path: process.env.FLASHCARD_SCREENSHOTS + "/draft-review-mobile.png", fullPage: true });
  }
  await page.getByLabel("Draft prompt").first().fill("Define potential difference.");
  await page.getByRole("button", { name: "Accept draft" }).first().click();
  await expect(page.getByText("Define potential difference.", { exact: true })).toBeVisible();
  await expect(page.getByLabel("Draft prompt")).toHaveCount(1);
  await page.getByRole("button", { name: "Reject draft" }).click();
  await expect(page.getByLabel("Draft prompt")).toHaveCount(0);
  await expect(page.getByText("State Ohm's law.", { exact: true })).toHaveCount(0);

  const origin = new URL(page.url()).origin;
  const upload = await page.request.post("/api/classroom/study/documents", {
    headers: { Origin: origin, "Idempotency-Key": crypto.randomUUID(),
      "X-Document-Name": "Voltage.txt", "Content-Type": "text/plain" },
    data: Buffer.from("Voltage measures potential difference."),
  });
  expect(upload.ok()).toBe(true);
  const document = await upload.json();
  await expect.poll(async () =>
    (await page.request.get("/api/classroom/study/documents/" + document.id + "/pages/1")).status(),
  ).toBe(200);
  await page.goto("/flashcards?document=" + document.id);
  await page.getByRole("button", { name: "Generated practice", exact: true }).click();
  await expect(page.getByLabel("Source", { exact: true })).toHaveValue(document.id);
  await page.getByLabel("Source type").selectOption("documents");
  await page.getByLabel("Source", { exact: true }).selectOption(document.id);
  await page.getByLabel("Passage search terms").fill("voltage");
  await page.getByRole("button", { name: "Generate drafts" }).click();
  await expect(page.getByRole("link", { name: "Open source page 1" })).toHaveCount(2);
  await page.getByRole("button", { name: "Accept draft" }).first().click();
  await expect(page.getByRole("link", { name: "Source page 1", exact: true })).toBeVisible();
  const removed = await page.request.delete("/api/classroom/study/documents/" + document.id, {
    headers: { Origin: origin },
  });
  expect(removed.status()).toBe(204);
  await page.reload();
  await page.getByRole("button", { name: "Generated practice", exact: true }).click();
  await expect(page.getByText("Define potential difference.", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "Source page 1", exact: true })).toHaveCount(0);

  const note = await page.request.post("/api/classroom/study/notes", {
    headers: { Origin: origin, "Idempotency-Key": crypto.randomUUID() },
    data: { kind: "topic", topic: "ohms-law" },
  });
  expect(note.ok()).toBe(true);
  const studyNote = await note.json();
  await page.goto("/flashcards?note=" + studyNote.id);
  await page.getByRole("button", { name: "Generated practice", exact: true }).click();
  await expect(page.getByLabel("Source", { exact: true })).toHaveValue(studyNote.id);
  await page.getByLabel("Source type").selectOption("note");
  await page.getByLabel("Source", { exact: true }).selectOption(studyNote.id);
  await page.getByRole("button", { name: "Generate drafts" }).click();
  await expect(page.getByLabel("Draft prompt")).toHaveCount(2);
  await page.getByRole("button", { name: "Accept draft" }).first().click();
  await expect(page.getByText(/From a study note/)).toBeVisible();
  expect((await page.request.delete("/api/classroom/study/notes/" + studyNote.id, {
    headers: { Origin: origin },
  })).status()).toBe(204);
  await page.reload();
  await page.getByRole("button", { name: "Generated practice", exact: true }).click();
  await expect(page.getByText("Define potential difference.", { exact: true })).toBeVisible();
  await expect(page.getByText(/From a study note/)).toHaveCount(0);
  page.once("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete deck" }).click();
  await expect(page.getByRole("button", { name: "Generated practice", exact: true })).toHaveCount(0);
});

test("interrupted deck setup is cleaned up without touching another learner's deck", async ({
  page, browser, baseURL, learnerEmail,
}) => {
  const collection = "/api/classroom/study/decks";
  await signIn(page, learnerEmail);
  const headers = { Origin: new URL(page.url()).origin, "Idempotency-Key": crypto.randomUUID() };
  const kept = await page.request.post(collection, { headers, data: { title: "Keep this deck" } });
  expect(kept.status()).toBe(201);
  const interruption = new Error("Intentional scenario interruption");
  const context = await browser.newContext({ baseURL });
  try {
    const interrupted = await context.newPage();
    await expect(withDisposableLearner(browser, baseURL, async (email) => {
      await signIn(interrupted, email);
      const initial = await interrupted.request.get(collection);
      expect(initial.status()).toBe(200);
      expect(await initial.json()).toEqual([]);
      const created = await interrupted.request.post(collection, {
        headers, data: { title: "Interrupted deck" },
      });
      expect(created.status()).toBe(201);
      throw interruption;
    })).rejects.toBe(interruption);
    const cleaned = await interrupted.request.get(collection);
    expect(cleaned.status()).toBe(200);
    expect(await cleaned.json()).toEqual([]);
    const untouched = await page.request.get(collection);
    expect(untouched.status()).toBe(200);
    expect(await untouched.json()).toEqual([await kept.json()]);
  } finally {
    await context.close();
  }
});
