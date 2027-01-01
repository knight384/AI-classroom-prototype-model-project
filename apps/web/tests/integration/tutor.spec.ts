import { expect, test, signIn } from "./learner";

test("Ask Anything saves a private conversation and opens a cited page", async ({ page, learnerEmail }) => {
  await speechFixture(page);
  await page.goto("/tutor");
  await expect(page).toHaveURL(/\/auth\/login$/);
  const path = "/api/classroom/study/conversations";
  expect((await page.request.get(path)).status()).toBe(401);
  await page.getByLabel("Email").fill(learnerEmail);
  await page.getByLabel("Password", { exact: true }).fill("synthetic-success");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Your learner account is active.")).toBeVisible();
  await page.goto("/tutor");
  await expect(page.getByText("No conversations yet.")).toBeVisible();
  const origin = new URL(page.url()).origin;
  expect((await page.request.post(path, {
    headers: { Origin: "https://foreign.invalid", "Idempotency-Key": "foreign-tutor" },
    data: { title: "Foreign" },
  })).status()).toBe(403);
  const upload = await page.request.post("/api/classroom/study/documents", {
    headers: { "Idempotency-Key": crypto.randomUUID(), Origin: origin, "Content-Type": "text/plain", "X-Document-Name": "Voltage.txt" },
    data: Buffer.from("Voltage measures potential difference."),
  });
  expect(upload.ok()).toBe(true);
  const document = await upload.json();
  await expect.poll(async () => {
    const response = await page.request.get("/api/classroom/study/documents/" + document.id + "/pages/1");
    return response.status();
  }).toBe(200);
  await page.reload();
  await page.getByLabel("Conversation title").fill("Circuit review");
  await page.getByRole("button", { name: "Create conversation" }).click();
  await expect(page.getByRole("heading", { name: "Circuit review" })).toBeVisible();
  await page.getByRole("checkbox", { name: "Voltage.txt" }).check();
  await expect(page.getByText("Microphone listening.")).toHaveCount(0);
  for (const [failure, message] of [
    ["not-allowed", /Microphone permission was denied/],
    ["language-not-supported", /on-device language pack is unavailable/],
    ["no-speech", /No speech was recognized/],
    ["audio-capture", /Dictation failed/],
  ] as const) {
    await page.evaluate((error) => { document.documentElement.dataset.voiceFailure = error; }, failure);
    await page.getByRole("button", { name: "Start microphone" }).click();
    await expect(page.getByRole("status").filter({ hasText: message })).toBeVisible();
    await expect(page.getByLabel("Review transcript")).toHaveCount(0);
    await expect(page.getByLabel("Your question")).toBeEditable();
  }
  await page.evaluate(() => { delete document.documentElement.dataset.voiceFailure; });
  await page.getByRole("button", { name: "Start microphone" }).click();
  await expect(page.getByText("Microphone listening.")).toBeVisible();
  await page.getByRole("button", { name: "Cancel recording" }).click();
  await expect(page.getByLabel("Review transcript")).toHaveCount(0);
  await page.getByRole("button", { name: "Start microphone" }).click();
  await page.getByRole("button", { name: "Stop recording" }).click();
  await expect(page.getByLabel("Review transcript")).toHaveValue("Describe voltage.");
  await expect(page.getByLabel("Your question")).toHaveValue("");
  await page.getByLabel("Review transcript").fill("What does voltage measure?");
  if (process.env.TUTOR_SCREENSHOTS) {
    await page.screenshot({ path: process.env.TUTOR_SCREENSHOTS + "/tutor-transcript-review.png", fullPage: true });
  }
  await page.getByRole("button", { name: "Use transcript as question" }).click();
  await expect(page.getByLabel("Your question")).toHaveValue("What does voltage measure?");
  await expect(page.getByText("No questions yet.")).toBeVisible();
  const accepted = page.waitForResponse((response) =>
    response.request().method() === "POST" && new URL(response.url()).pathname.endsWith("/turn-jobs"),
  );
  await page.getByRole("button", { name: "Ask tutor" }).click();
  const receipt = await accepted;
  expect(receipt.status()).toBe(202);
  expect(await receipt.json()).toMatchObject({ state: "queued" });
  const citation = page.getByRole("link", { name: "Voltage.txt · Page 1" });
  await expect(citation).toBeVisible();
  await page.getByRole("button", { name: "Read tutor answer" }).click();
  await expect(page.getByText("Preparing narration…")).toBeVisible();
  await expect(page.getByText("Speaking.")).toHaveCount(0);
  await page.evaluate(() => window.dispatchEvent(new Event("test-speech-start")));
  await expect(page.getByText("Speaking.")).toBeVisible();
  await page.getByRole("button", { name: "Start microphone" }).click();
  await expect(page.getByText("Microphone listening.")).toBeVisible();
  expect(await page.locator("html").getAttribute("data-cancelled-audio")).toBe("1");
  await page.getByRole("button", { name: "Cancel recording" }).click();
  await expect(page.getByText("Speaking.")).toHaveCount(0);
  const captures = process.env.TUTOR_SCREENSHOTS;
  if (captures) await page.screenshot({ path: captures + "/tutor-cited-answer-mobile.png", fullPage: true });
  const preview = page.getByRole("button", { name: "Preview page 1" });
  await preview.press("Enter");
  await expect(page.getByRole("dialog").getByText("Voltage measures potential difference.")).toBeVisible();
  if (captures) await page.screenshot({ path: captures + "/preview.png" });
  await page.keyboard.press("Escape");
  await expect(preview).toBeFocused();
  await expect(page.locator("dialog").getByText("Voltage measures potential difference.")).toHaveCount(0);
  if (captures) await page.screenshot({ path: captures + "/return.png" });
  await citation.click();
  await expect(page.getByRole("heading", { name: "Extracted text · Voltage.txt" })).toBeVisible();
  await expect(page.getByText("Voltage measures potential difference.", { exact: true })).toBeVisible();

  const removed = await page.request.delete("/api/classroom/study/documents/" + document.id, { headers: { Origin: origin } });
  expect(removed.status()).toBe(204);
  await page.goto("/tutor");
  await page.getByRole("button", { name: "Circuit review", exact: true }).click();
  await expect(page.getByText("This answer was withdrawn because a source was deleted.")).toBeVisible();
  await expect(citation).toHaveCount(0);
  await page.getByRole("button", { name: "Delete conversation", exact: true }).click();
  await page.getByRole("button", { name: "Delete conversation permanently" }).click();
  await expect(page.getByText("No conversations yet.")).toBeVisible();

  await page.evaluate(() => {
    Object.defineProperty(window, "SpeechRecognition", { value: undefined, configurable: true });
    Object.defineProperty(window, "webkitSpeechRecognition", { value: undefined, configurable: true });
  });
  await page.getByLabel("Conversation title").fill("Text fallback");
  await page.getByRole("button", { name: "Create conversation" }).click();
  await expect(page.getByText(/On-device dictation is unavailable/)).toBeVisible();
  await expect(page.getByRole("button", { name: "Start microphone" })).toHaveCount(0);
  await expect(page.getByLabel("Your question")).toBeEditable();

  await page.getByRole("button", { name: "Menu", exact: true }).click();
  await page.getByRole("link", { name: "Visual learning" }).click();
  const narration = page.getByRole("region", { name: "Read whiteboard step" });
  await page.evaluate(() => {
    document.documentElement.dataset.noLocalVoice = "1";
    window.speechSynthesis.dispatchEvent(new Event("voiceschanged"));
  });
  await expect(narration.getByText(/No compatible on-device voice/)).toBeVisible();
  await expect(page.getByRole("heading", { name: "Relate voltage, current and resistance" })).toBeVisible();
  await page.evaluate(() => {
    delete document.documentElement.dataset.noLocalVoice;
    window.speechSynthesis.dispatchEvent(new Event("voiceschanged"));
  });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await narration.getByRole("button", { name: "Read whiteboard step" }).click();
  await expect(narration.getByText("Preparing narration…")).toBeVisible();
  await page.getByText("Choose guide").click();
  await page.getByRole("radio", { name: /Tavi Reed/ }).check();
  if (captures) await page.screenshot({ path: captures + "/guide.png" });
  await page.getByText("Apply").click();
  await expect(page.locator("html")).toHaveAttribute("data-cancelled-audio", "1");
  await page.evaluate(() => window.dispatchEvent(new Event("test-speech-start")));
  await expect(narration.getByText("Speaking.")).toHaveCount(0);
  await expect(narration.getByRole("button", { name: "Read whiteboard step" })).toBeVisible();
  await narration.getByRole("button", { name: "Read whiteboard step" }).click();
  await expect(narration.getByText("Preparing narration…")).toBeVisible();
  await page.evaluate(() => window.dispatchEvent(new Event("test-speech-start")));
  await expect(narration.getByText("Speaking.")).toBeVisible();
  expect(await narration.locator("svg").evaluate((svg) => getComputedStyle(svg).animationName)).toBe("none");
  await page.getByRole("button", { name: "Next step" }).click();
  await expect(narration.getByText("Speaking.")).toHaveCount(0);
  await expect(page.locator("html")).toHaveAttribute("data-cancelled-audio", "2");

  await narration.getByRole("button", { name: "Read whiteboard step" }).click();
  await expect(narration.getByText("Preparing narration…")).toBeVisible();
  await page.evaluate(() => window.dispatchEvent(new Event("pagehide")));
  await expect(narration.getByText("Preparing narration…")).toHaveCount(0);
  await expect(page.locator("html")).toHaveAttribute("data-cancelled-audio", "3");
});

test("guide attribution survives switching and unsupported evidence", async ({ page, learnerEmail }) => {
  await signIn(page, learnerEmail);
  const shots = process.env.TUTOR_SCREENSHOTS;
  const capture = async (name: string) => {
    if (shots) await page.screenshot({ path: shots + "/" + name + ".png", fullPage: true });
  };
  const origin = new URL(page.url()).origin;
  const base = "/api/classroom/study/documents";
  const file = await page.request.post(base, {
    headers: { Origin: origin, "Content-Type": "text/plain", "X-Document-Name": "Circuit.txt",
      "Idempotency-Key": crypto.randomUUID() },
    data: Buffer.from("Voltage measures potential difference."),
  });
  expect(file.ok()).toBe(true);
  const { id } = await file.json();
  await expect.poll(async () => (await page.request.get(base + "/" + id + "/pages/1")).status()).toBe(200);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/tutor");
  const choose = async (name: string) => {
    await page.locator(".guide-trigger").press("Enter");
    await page.getByRole("radio", { name: new RegExp(name) }).check();
    await page.getByText("Apply", { exact: true }).press("Enter");
  };
  await choose("Nera Vale");
  await page.getByLabel("Conversation title").fill("Electric potential");
  await page.getByRole("button", { name: "Create conversation" }).click();
  await page.getByRole("checkbox", { name: /Circuit.txt/ }).check();
  const input = page.getByLabel("Your question");
  const ask = page.getByRole("button", { name: "Ask tutor" });
  await input.fill("What does voltage measure?");
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  let writes = 0;
  await page.route("**/turn-jobs", async route => {
    if (route.request().method() !== "POST") return route.continue();
    writes++;
    if (writes === 1) await gate;
    await route.continue();
  });
  const begin = performance.now();
  await ask.press("Enter");
  await expect(page.getByText("Stop waiting")).toBeVisible();
  console.log("Pending UI ms", Math.round(performance.now() - begin));
  try {
    await choose("Tavi Reed");
    await capture("switch");
    expect(writes).toBe(1);
  } finally { release(); }
  await expect(page.getByText(/Nera Vale · Structured Teacher · Document sources/)).toBeVisible();
  await expect(page.getByRole("link", { name: "Circuit.txt · Page 1" })).toBeVisible();
  const reply = page.getByRole("status").filter({hasText:"New reply from"});
  await expect(reply).toContainText("Nera Vale");
  await expect(reply).not.toContainText("potential difference");
  await expect(page.locator("#tutor-transcript")).not.toHaveAttribute("aria-live");
  await capture("mobile");
  await page.setViewportSize({width: 1440,height: 900});
  await capture("desktop");
  await page.getByText("Account menu", { exact: true }).click();
  await page.getByLabel("Theme").selectOption("dark");
  await page.getByText("Account menu", { exact: true }).click();
  await input.fill("Zoology");
  await page.route("**/turn-jobs", route => route.fulfill({status:503,json:{}}), { times: 1 });
  await ask.click();
  await expect(input).toBeEditable();
  await expect(page.locator('p[role="alert"]')).toBeVisible();
  await capture("error");
  await ask.click();
  await expect(page.getByText(/I found no matching passage/)).toBeVisible();
  await expect(page.getByText(/Tavi Reed · Friendly Tutor · No supporting citations/)).toBeVisible();
  await capture("recovery-dark");
  expect(writes).toBe(2);
  const mode = page.getByLabel("Teaching approach");
  const started = performance.now();
  for (const value of ["predict","simpler","deeper","check","clarify","direct"]) {
    await mode.selectOption(value);
    await expect(mode).toHaveValue(value);
  }
  console.log("Six mode selections ms", Math.round(performance.now()-started));
  expect(writes).toBe(2);
  for (const [value, label] of [["socratic","Socratic question"], ["hint","Next hint"], ["example","Worked example"]]) {
    await mode.selectOption(value);
    await input.fill("Explain voltage");
    await ask.click();
    await expect(page.getByText(label, {exact:true}).filter({visible:true}).first()).toBeVisible();
    await expect(input).toHaveValue("");
    const sample = value === "hint" ? /Hint: consider/ : value === "example" ? /6 V − 2 V = 4 V/ : /Which two points/;
    await expect(page.getByText(sample)).toBeVisible();
    await capture(value);
  }
  expect(writes).toBe(5);
  await expect(page.getByLabel("Circuit.txt")).toBeChecked();
  const open = async (label: string) => {
    const link = page.getByRole("link", {name:label}).first();
    const url = await link.getAttribute("href");
    expect(url).toContain("document=" + id);
    const tab = await page.context().newPage();
    let posts = 0;
    tab.on("request", r => { if (r.method()==="POST" && r.url().includes("/api/classroom/")) posts++; });
    await tab.goto(url!);
    return {tab, posts:()=>posts};
  };
  const visual = await open("Explore diagrams");
  await expect(visual.tab.locator("#visual-source")).toHaveValue(id);
  if (shots) await visual.tab.screenshot({path:shots+"/visual.png",fullPage:true});
  expect(visual.posts()).toBe(0);
  await visual.tab.close();
  const cards = await open("Review card drafts");
  await expect(cards.tab.getByText("No decks yet.")).toBeVisible();
  if (shots) await cards.tab.screenshot({path:shots+"/revision.png",fullPage:true});
  expect(cards.posts()).toBe(0);
  await cards.tab.close();
  const notes = await open("Prepare notes");
  await expect(notes.tab.getByLabel("Circuit.txt")).toBeChecked();
  expect(notes.posts()).toBe(0);
  await notes.tab.close();
  await expect(page.getByRole("link",{name:"Prepare notes"}).first()).toHaveAttribute("href","/notes?document="+id);
  const plan = await open("Plan revision");
  await expect(plan.tab.getByRole("link",{name:"Review source · Circuit.txt"})).toHaveAttribute("href","/study?document="+id+"&page=1");
  if (shots) await plan.tab.screenshot({path:shots+"/plan.png",fullPage:true});
  expect(plan.posts()).toBe(0);
  await plan.tab.close();
  expect(writes).toBe(5);
});

async function speechFixture(page: import("@playwright/test").Page) {
  await page.addInitScript(() => {
    class LocalRecognition extends EventTarget {
      get processLocally() { return this.local; }
      set processLocally(value: boolean) { this.local = value; }
      private local = false;
      start() {
        if (!this.local) throw Error("Dictation must remain local");
        const failure = document.documentElement.dataset.voiceFailure;
        if (failure) {
          this.dispatchEvent(Object.assign(new Event("error"), { error: failure }));
          return;
        }
        this.dispatchEvent(new Event("audiostart"));
      }
      stop() {
        this.dispatchEvent(Object.assign(new Event("result"), {
          results: [{ isFinal: true, 0: { transcript: "Describe voltage." } }],
        }));
        this.dispatchEvent(new Event("end"));
      }
      abort() {
        this.stop();
      }
    }
    Object.defineProperty(window, "SpeechRecognition", { value: LocalRecognition, configurable: true });
    const synth = Object.assign(new EventTarget(), {
      getVoices: () => document.documentElement.dataset.noLocalVoice ? [] : [
        { lang: "en-US", localService: false }, { lang: "en-US", localService: true },
      ],
      speak: (utterance: FakeUtterance) => {
        if (!utterance.voice?.localService) throw Error("Narration must use a local voice");
        window.addEventListener("test-speech-start", () => utterance.onstart?.(), { once: true });
      },
      cancel: () => {
        const root = document.documentElement;
        root.dataset.cancelledAudio = String(Number(root.dataset.cancelledAudio ?? 0) + 1);
      },
    });
    class FakeUtterance {
      voice?: { localService: boolean };
      onstart?: () => void;
    }
    Object.defineProperty(window, "speechSynthesis", { value: synth, configurable: true });
    Object.defineProperty(window, "SpeechSynthesisUtterance", { value: FakeUtterance, configurable: true });
  });
}

for (const active of [true, false]) {
  test("withdrawal invalidates " + (active ? "active" : "queued") + " tutor speech", async ({ page, learnerEmail }) => {
    await speechFixture(page);
    await signIn(page, learnerEmail);
    const origin = new URL(page.url()).origin;
    const path = "/api/classroom/study/documents";
    const uploaded = await page.request.post(path, {
      headers: { Origin: origin, "Content-Type": "text/plain", "X-Document-Name": "Units.txt",
        "Idempotency-Key": crypto.randomUUID() },
      data: Buffer.from("Voltage measures potential difference."),
    });
    expect(uploaded.ok()).toBe(true);
    const { id } = await uploaded.json();
    await expect.poll(async () => (await page.request.get(path + "/" + id + "/pages/1")).status()).toBe(200);
    const library = await page.context().newPage();
    await library.goto("/study");
    await page.goto("/tutor?document=" + id);
    await page.getByLabel("Conversation title").fill("Units");
    await page.getByRole("button", { name: "Create conversation" }).click();
    await expect(page.getByLabel("Units.txt")).toBeChecked();
    await page.getByLabel("Your question").fill("Explain voltage");
    await page.getByRole("button", {name:"Ask tutor"}).click();
    await page.getByRole("button", {name:"Read tutor answer"}).click();
    await expect(page.getByText("Preparing narration…")).toBeVisible();
    if (active) {
      await page.evaluate(() => window.dispatchEvent(new Event("test-speech-start")));
      await expect(page.getByText("Speaking.")).toBeVisible();
    }
    await library.getByRole("button", {name:"Delete Units.txt"}).click();
    await page.getByRole("button", {name:"Preview page 1"}).click();
    await expect(page.getByRole("dialog").getByText("Voltage measures potential difference.")).toBeVisible();
    const deleted = library.waitForResponse(r => r.request().method() === "DELETE" && r.url().endsWith(id));
    await library.getByRole("button", {name:"Delete document",exact:true}).click();
    expect((await deleted).status()).toBe(204);
    const start = performance.now();
    await expect(page.getByText(/Source unavailable. Dependent answers/)).toBeVisible();
    await expect(page.getByText("Voltage measures potential difference.")).toHaveCount(0);
    await expect(page.getByRole("dialog")).toHaveCount(0);
    await expect(page.locator("html")).toHaveAttribute("data-cancelled-audio","1");
    console.log("Withdrawal observed after DELETE response ms",active,Math.round(performance.now()-start));
    await page.evaluate(() => window.dispatchEvent(new Event("test-speech-start")));
    await expect(page.getByText("Speaking.")).toHaveCount(0);
    await expect(page.getByRole("button", {name:"Read tutor answer"})).toHaveCount(0);
    if (process.env.TUTOR_SCREENSHOTS) await page.screenshot({path:process.env.TUTOR_SCREENSHOTS + "/withdraw-" + active + ".png",fullPage:true});
    await library.close();
  });
}

test("signing out in another tab removes the old private transcript", async ({page,learnerEmail}) => {
  await signIn(page,learnerEmail);
  await page.goto("/tutor");
  await page.getByLabel("Conversation title").fill("Private session");
  await page.getByRole("button",{name:"Create conversation"}).click();
  await expect(page.getByRole("heading",{name:"Private session"})).toBeVisible();
  const other = await page.context().newPage();
  await other.goto("/dashboard");
  await other.getByText("Account menu",{exact:true}).click();
  await other.getByRole("button",{name:"Sign out"}).click();
  await expect(page.getByRole("main").getByRole("alert").filter({ hasText: /Session changed/ })).toBeVisible();
  await expect(page.getByText("Private session")).toHaveCount(0);
  await expect(other).toHaveURL(/auth\/login/);
  await signIn(other,"integration+" + crypto.randomUUID() + "@example.test");
  await other.goto("/tutor");
  await expect(other.getByText("No conversations yet.")).toBeVisible();
  await other.close();
});
