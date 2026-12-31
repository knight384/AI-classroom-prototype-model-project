import type { Page } from "@playwright/test";
import { expect, signIn, test } from "./learner";
import { profileFor } from "../../src/lib/voice";
import { catalog } from "../../src/lib/guides.generated";

test("T10 original profiles exclude unauthorized collections", () => {
  for (const guide of catalog.entries) {
    expect(profileFor(guide)).toBeDefined();
    expect(profileFor({...guide, collection:"unlicensed"})).toBeUndefined();
  }
});

test("T10 local speech ownership, stale events, controls and session withdrawal", async ({page, learnerEmail}) => {
  await installSpeech(page);
  await signIn(page,learnerEmail);
  await page.setViewportSize({width:390,height:844});
  await page.emulateMedia({reducedMotion:"reduce",colorScheme:"dark"});
  await page.goto("/visuals");
  const emit = (event:string) => page.evaluate(name => { window.dispatchEvent(new Event(name)); },event);
  const control = (name:string) => page.getByRole("button",{name,exact:true});
  const read=control("Read whiteboard step");
  const account=page.getByText("Account menu",{exact:true});
  await expect(read).toBeVisible();
  const writes:string[]=[];
  page.on("request",r=>{ if(r.method()==="POST") writes.push(r.method()); });
  await account.click();
  await expect(page.getByRole("option",{name:/Cloud/})).toHaveCount(0);
  await page.getByLabel("Allow read aloud").uncheck();
  await expect(read).toHaveCount(0);
  await page.getByLabel("Allow read aloud").check();
  await page.getByLabel("Device voice").selectOption({label:"Second · en-US"});
  await page.getByLabel("Playback speed").selectOption("1.25");
  const volume=page.getByRole("slider",{name:/Volume/});
  await volume.press("Home");
  await expect(read).toHaveCount(0);
  await volume.press("End");
  const shots=process.env.SPEECH_SCREENSHOTS;
  if(shots) await page.screenshot({path:shots+"/settings.png"});
  await account.click();
  await read.press("Enter");
  await expect(page.getByText("Preparing narration…")).toBeVisible();
  await page.locator(".guide-trigger").click();
  await page.getByRole("radio",{name:/Tavi Reed/}).check();
  await control("Apply").click();
  await emit("late");
  await expect(page.getByText("Speaking.")).toHaveCount(0);
  await read.click();
  await expect(page.locator("html")).toHaveAttribute("data-speech",JSON.stringify(["Second",1.25,1.05,1]));
  await emit("begin");
  await expect(page.getByText("Speaking.")).toBeVisible();
  await control("Pause narration").press("Enter");
  await expect(page.getByText("Narration paused.")).toBeVisible();
  await control("Resume narration").click();
  await expect(page.getByText("Reading with Tavi Reed")).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy();
  if(shots) await page.screenshot({path:shots+"/speaking.png",fullPage:true});
  await emit("finish");
  await expect(page.getByText("Narration complete.")).toBeVisible();
  await read.click();
  await control("Stop narration").click();
  await read.click();
  await emit("fail");
  await expect(page.getByText(/could not play/)).toBeVisible();
  await read.click();
  await emit("remove");
  await expect(read).toHaveCount(0);
  await expect(page.locator("html")).toHaveAttribute("data-stops","4");
  expect(writes).toEqual([]);
  await account.click();
  await page.getByLabel("Device voice").selectOption("");
  await account.click();
  await read.click();
  await page.evaluate(()=>window.dispatchEvent(new CustomEvent("study-source-withdrawal",{detail:"session-ended"})));
  await expect(page.locator("html")).toHaveAttribute("data-stops","5");
  await expect(read).toHaveCount(0);
  expect(await page.locator("html").getAttribute("data-overlap")).toBeNull();
});

async function installSpeech(page: Page) {
  await page.addInitScript(() => {
    const root = () => document.documentElement.dataset;
    const local = {lang:"en-US", name:"Local", voiceURI:"local", localService:true};
    const second = {...local, name:"Second", voiceURI:"second"};
    let current: SpeechSynthesisUtterance | undefined;
    let missing = false;
    const synth = Object.assign(new EventTarget(), {
      getVoices: () => [local, {...local, name:"Cloud", localService:false}, ...(missing ? [] : [second])],
      speak(u: SpeechSynthesisUtterance) {
        if (current) root().overlap = "yes";
        current = u;
        root().speech = JSON.stringify([u.voice?.name, u.rate, u.pitch, u.volume]);
        const stale = u.onstart;
        window.addEventListener("late", () => stale?.call(u, new Event("start") as SpeechSynthesisEvent), {once:true});
      },
      cancel() { current = undefined; root().stops = String(Number(root().stops || 0)+1); },
      pause() { current?.onpause?.(new Event("pause") as SpeechSynthesisEvent); },
      resume() { current?.onresume?.(new Event("resume") as SpeechSynthesisEvent); },
    });
    window.addEventListener("begin", () => current?.onstart?.(new Event("start") as SpeechSynthesisEvent));
    window.addEventListener("finish", () => {
      const old=current; current=undefined;
      old?.onend?.(new Event("end") as SpeechSynthesisEvent);
    });
    window.addEventListener("fail", () => current?.onerror?.(new Event("error") as SpeechSynthesisErrorEvent));
    window.addEventListener("remove", () => { missing=true; synth.dispatchEvent(new Event("voiceschanged")); });
    Object.defineProperty(window,"speechSynthesis",{value:synth});
    Object.defineProperty(window,"SpeechSynthesisUtterance",{value:class {}});
  });
}

test("T10 a second reader replaces the first and navigation ends the session", async ({page, learnerEmail}) => {
  await installSpeech(page);
  await signIn(page,learnerEmail);
  await page.goto("/classroom");
  await page.getByRole("button",{name:"Start Ohm's law"}).click();
  await expect(page.getByRole("heading",{name:"Practice assessment"})).toBeVisible({timeout:15000});
  const html = page.locator("html");
  const start = async (name: string) => {
    await page.getByRole("button",{name,exact:true}).first().click();
    await page.evaluate(()=>window.dispatchEvent(new Event("begin")));
    await expect(page.getByText("Speaking.",{exact:true})).toHaveCount(1);
  };
  const writes: string[] = [];
  page.on("request", r=>{ if (r.method()==="POST") writes.push(r.method()); });
  await start("Read Teacher explanation");
  await start("Read Classmate question");
  await expect(html).toHaveAttribute("data-stops","1");
  await page.getByRole("button",{name:"Menu",exact:true}).click();
  await page.getByRole("dialog").getByRole("link",{name:"Visual learning",exact:true}).click();
  await expect(page.getByRole("button",{name:"Read whiteboard step"})).toBeVisible();
  await expect(html).toHaveAttribute("data-stops","2");
  await page.evaluate(()=>window.dispatchEvent(new Event("late")));
  await expect(page.getByText("Speaking.",{exact:true})).toHaveCount(0);
  await start("Read whiteboard step");
  expect(await html.getAttribute("data-overlap")).toBeNull();
  expect(writes).toEqual([]);
  const stops: string[] = [];
  await page.exposeFunction("recordStop",()=>{ stops.push("stop"); });
  await page.evaluate(()=>{
    const engine = window.speechSynthesis;
    const cancel = engine.cancel.bind(engine);
    engine.cancel = () => {
      cancel();
      void (window as Window & {recordStop?:()=>void}).recordStop?.();
    };
  });
  await page.getByText("Account menu",{exact:true}).click();
  await page.getByRole("button",{name:"Sign out"}).click();
  await expect(page.getByText("Account menu",{exact:true})).toHaveCount(0);
  await expect.poll(()=>stops.length).toBe(1);
});
