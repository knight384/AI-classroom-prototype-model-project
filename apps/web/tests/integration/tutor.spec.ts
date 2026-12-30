import { expect, test } from "./learner";

test("Ask Anything saves a private conversation and opens a cited page", async ({ page, learnerEmail }) => {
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
