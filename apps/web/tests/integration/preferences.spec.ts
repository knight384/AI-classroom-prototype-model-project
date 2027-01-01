import type { Page } from "@playwright/test";
import { randomUUID } from "node:crypto";
import { expect, signIn, test } from "./learner";

const endpoint = "/api/classroom/me/preferences";
const menu = (p: Page) => p.getByText("Account menu", { exact:true });
const panel = (p: Page) => p.getByRole("region", {name:"Guide preferences"});
const save = (p: Page) => panel(p).getByRole("button", {name:"Save preferences"});
async function open(p: Page) {
  await menu(p).press("Enter");
  await expect(panel(p).getByText("Preferences loaded")).toBeVisible();
}
async function logout(p: Page) {
  if (new URL(p.url()).pathname === "/account") await p.keyboard.press("Escape");
  await p.getByRole("button", { name:"Sign out" }).click();
  await expect(menu(p)).toHaveCount(0);
}
async function shot(p: Page, name: string) {
  if (process.env.PREFERENCE_SCREENSHOTS) {
    await panel(p).scrollIntoViewIfNeeded();
    await p.screenshot({path:process.env.PREFERENCE_SCREENSHOTS+"/"+name+".png"});
  }
}

test("portable guide, silent restoration, missing device voice, account separation and reset", async ({page,learnerEmail})=>{
  await page.setViewportSize({width:390,height:844});
  await page.emulateMedia({reducedMotion:"reduce",colorScheme:"dark"});
  const unexpected:string[] = [];
  await page.exposeFunction("recordStart", (type:string)=>unexpected.push(type));
  await page.addInitScript(()=>{
    const record = (window as unknown as {recordStart:(type:string)=>void}).recordStart;
    Object.defineProperty(window,"speechSynthesis",{value:Object.assign(new EventTarget(),{
      speak:()=>record("speech"), cancel:()=>{},
      getVoices:()=>sessionStorage.getItem("missing") ? [] :
        [{name:"Fixture",lang:"en-US",localService:true,voiceURI:"synthetic"}],
    })});
    Object.defineProperty(navigator.mediaDevices,"getUserMedia",{value:()=>record("mic")});
    Object.defineProperty(window,"SpeechRecognition",{value:class { start(){record("recognition");} }});
  });
  await signIn(page,learnerEmail);
  const posts:string[] = [];
  page.on("request",r=>{if(r.method()==="POST" && r.url().includes("/api/classroom/")) posts.push(new URL(r.url()).pathname);});
  await page.goto("/dashboard");
  const headerHeight=await page.locator(".workspace-head").evaluate(el=>el.clientHeight);
  await open(page);
  await expect(panel(page)).toContainText("Saved guide · Role defaults");
  await page.keyboard.press("Escape");
  await expect(menu(page)).toBeFocused();
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio",{name:/Tavi Reed/}).check();
  await page.getByRole("dialog").getByRole("button",{name:"Apply"}).click();
  await menu(page).click();
  await page.getByLabel("Device voice").selectOption({label:"Fixture · en-US"});
  await page.getByLabel("Playback speed").selectOption("1.25");
  await page.getByLabel("Text-only portraits").check();
  await expect(panel(page)).toContainText("Unsaved changes");
  await save(page).press("Enter");
  await expect(panel(page).getByText("Preferences saved.")).toBeVisible();
  await expect(save(page)).toBeFocused();
  await shot(page,"mobile-saved");
  await page.evaluate(()=>sessionStorage.setItem("missing","yes"));
  await page.reload();
  await expect(page.locator(".guide-trigger")).toContainText("Tavi Reed");
  expect(await page.locator(".workspace-head").evaluate(el=>el.clientHeight)).toBe(headerHeight);
  await open(page);
  await expect(page.getByLabel("Device voice").locator("option:checked")).toHaveText("Selected voice unavailable");
  await expect(page.getByLabel("Playback speed")).toHaveValue("1.25");
  await expect(page.getByLabel("Text-only portraits")).toBeChecked();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  expect(posts).toEqual([endpoint]);
  expect(unexpected).toEqual([]);
  console.log("restore resources",await page.evaluate(()=>performance.getEntriesByType("resource")
    .filter(r=>r.name.endsWith("/me/preferences")).map(r=>[r.duration,r.startTime+r.duration])));
  await logout(page);
  await signIn(page,"integration+"+randomUUID()+"@example.test");
  await open(page);
  await expect(panel(page)).toContainText("Saved guide · Role defaults");
  await expect(page.getByLabel("Text-only portraits")).not.toBeChecked();
  await logout(page);
  await signIn(page,learnerEmail);
  await open(page);
  await expect(panel(page)).toContainText("Saved guide · Tavi Reed");
  const reset = panel(page).getByRole("button",{name:"Reset preferences"});
  const confirm = page.getByRole("dialog",{name:"Reset guide preferences?"});
  await reset.press("Enter");
  await expect(confirm.getByRole("button",{name:"Cancel"})).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(reset).toBeFocused();
  await expect(page.getByLabel("Text-only portraits")).toBeChecked();
  await reset.press("Enter");
  if (process.env.PREFERENCE_SCREENSHOTS) {
    await page.screenshot({path:process.env.PREFERENCE_SCREENSHOTS+"/reset.png"});
  }
  await confirm.getByRole("button",{name:"Use defaults"}).press("Enter");
  await expect(reset).toBeFocused();
  await expect(page.getByLabel("Text-only portraits")).not.toBeChecked();
  await expect(panel(page)).toContainText("Saved guide · Tavi Reed");
  await save(page).click();
  await expect(panel(page)).toContainText("Saved guide · Role defaults");
  await page.reload();
  await open(page);
  await expect(page.getByLabel("Playback speed")).toHaveValue("1");
  expect(unexpected).toEqual([]);
});

test("concurrent tabs protect dirty edits and synchronize clean tabs",async ({page,context,learnerEmail})=>{
  await signIn(page,learnerEmail);
  await open(page);
  const tab=await context.newPage();
  await tab.goto("/dashboard");
  await open(tab);
  await tab.getByLabel("Allow read aloud").uncheck();
  await page.getByLabel("Text-only portraits").check();
  await save(page).click();
  await expect(panel(page)).toContainText("Preferences saved.");
  const stale=tab.waitForResponse(r=>r.url().endsWith(endpoint) && r.request().method()==="POST");
  await save(tab).click();
  expect((await stale).status()).toBe(409);
  await expect(panel(tab).getByRole("status")).toContainText("Preferences changed");
  await shot(tab,"conflict");
  await panel(tab).getByRole("button",{name:"Reload saved preferences"}).click();
  await expect(tab.getByLabel("Text-only portraits")).toBeChecked();
  await expect(tab.getByLabel("Allow read aloud")).toBeChecked();
  await tab.getByLabel("Allow read aloud").uncheck();
  await save(tab).click();
  await expect(page.getByLabel("Allow read aloud")).not.toBeChecked();
  console.log("tab API durations",await page.evaluate(()=>performance.getEntriesByType("resource")
    .filter(r=>r.name.endsWith("/me/preferences")).map(r=>r.duration)));
});

test("lost save acknowledgement retries exactly and logout fences a delayed response", async ({page,context,learnerEmail})=>{
  await signIn(page,learnerEmail);
  await open(page);
  const keys:string[]=[];
  let release!:()=>void;
  const barrier=new Promise<void>(resolve=>{release=resolve;});
  let accepted!:()=>void;
  const delayed=new Promise<void>(resolve=>{accepted=resolve;});
  await page.route("**"+endpoint,async route=>{
    const req=route.request();
    if(req.method()!=="POST") return route.continue();
    keys.push(req.headers()["idempotency-key"]);
    const response=await route.fetch();
    expect(response.status()).toBe(200);
    if(keys.length===1) return route.abort("failed");
    if(keys.length===3) { accepted(); await barrier; }
    await route.fulfill({response});
  });
  await page.getByLabel("Text-only portraits").check();
  await save(page).click();
  await panel(page).getByText("Retry save").click();
  await expect(panel(page)).toContainText("Preferences saved.");
  expect(keys[0]).toBeTruthy();
  expect(keys[1]).toBe(keys[0]);
  const tab=await context.newPage();
  await tab.goto("/dashboard");
  await open(tab);
  await page.getByLabel("Allow read aloud").uncheck();
  await save(page).click();
  try {
    await delayed;
    await logout(tab);
    await expect(panel(page)).toContainText("Session changed");
  } finally { release(); }
  await page.unrouteAll({behavior:"wait"});
  await expect(page.getByLabel("Text-only portraits")).toHaveCount(0);
  await expect(panel(page)).not.toContainText("Saved guide");
});

test("preferences keep active answers and survive independent memory clearing",async ({page,learnerEmail})=>{
  await signIn(page,learnerEmail);
  await page.goto("/classroom");
  await page.getByRole("button",{name:"Start Ohm's law"}).click();
  await expect(page.getByRole("heading",{name:"Practice assessment"})).toBeVisible({timeout:15_000});
  await page.getByRole("button",{name:/^Question 1,/}).click();
  const answer=page.getByRole("radio",{name:/^A[.]/});
  await answer.check();
  const lesson=page.url();
  const writes:string[]=[];
  page.on("request",r=>{if(r.method()==="POST" && r.url().includes("/api/classroom/"))writes.push(new URL(r.url()).pathname);});
  await page.locator(".guide-trigger").press("Enter");
  await page.getByRole("dialog").getByRole("radio",{name:/Luma Crest/}).check();
  await page.getByRole("dialog").getByRole("button",{name:"Apply"}).click();
  await menu(page).click();
  await save(page).click();
  await expect(panel(page)).toContainText("Saved guide · Luma Crest");
  await expect(answer).toBeChecked();
  await expect(page.locator("#discussion [data-guide-state]")).toContainText("Luma Crest");
  expect(page.url()).toBe(lesson);
  expect(writes).toEqual([endpoint]);
  await page.goto("/memory");
  await page.getByRole("button",{name:"Clear learning memory"}).click();
  await page.getByRole("button",{name:"Clear memory",exact:true}).click();
  await expect(page.getByText("Memory clearing and checkpoint cleanup are complete.")).toBeVisible({timeout:15_000});
  await page.goto(lesson);
  await expect(page.locator(".guide-trigger")).toContainText("Luma Crest");
  await expect(page.getByText("This lesson or its practice window has expired.")).toBeVisible();
  await expect(answer).toHaveCount(0);
});

test("independent browser profile restores across routes without enabling timed help", async ({page,browser,baseURL,learnerEmail})=>{
  await signIn(page,learnerEmail);
  await page.goto("/dashboard");
  await page.locator(".guide-trigger").click();
  await page.getByRole("dialog").getByRole("radio",{name:/Nera Vale/}).check();
  await page.getByRole("dialog").getByRole("button",{name:"Apply"}).click();
  await menu(page).click();
  await save(page).click();
  await expect(panel(page)).toContainText("Saved guide · Nera Vale");
  const other=await browser.newContext({baseURL,viewport:{width:1280,height:850}});
  try {
    const desktop=await other.newPage();
    await desktop.addInitScript(()=>{
      Object.defineProperty(window,"speechSynthesis",{value:undefined});
      Object.defineProperty(window,"SpeechRecognition",{value:undefined});
    });
    await signIn(desktop,learnerEmail);
    await desktop.goto("/dashboard");
    await open(desktop);
    await expect(panel(desktop)).toContainText("Saved guide · Nera Vale");
    await shot(desktop,"desktop-restored");
    await desktop.keyboard.press("Escape");
    const calls:string[]=[];
    desktop.on("request",r=>{if(r.url().endsWith(endpoint)) calls.push(r.method());});
    for(const path of ["/tutor","/visuals","/flashcards","/exams","/exams/mock"]) {
      await desktop.locator("aside a[href='"+path+"']").first().click();
      await expect(desktop).toHaveURL(new URL(path,desktop.url()).href);
      await expect(desktop.locator(".guide-trigger")).toContainText("Nera Vale");
    }
    expect(calls).toEqual([]);
    await desktop.getByLabel("Ohm's law",{exact:true}).check();
    await desktop.getByLabel("Question count").fill("2");
    await desktop.getByRole("button",{name:"Start timed exam"}).click();
    await desktop.getByRole("button",{name:"Confirm start"}).click();
    await expect(desktop.getByRole("timer")).toBeVisible();
    await desktop.reload();
    await desktop.getByRole("button",{name:"Resume exam"}).click();
    await expect(desktop.getByRole("timer")).toBeVisible();
    await expect(desktop.locator('header [data-guide-state="paused"]')).toHaveText(/Nera Vale.*guidance paused/);
    await expect(desktop.locator("main").getByRole("button",{name:/^Read |microphone/i})).toHaveCount(0);
    await expect(desktop.getByText(/^Correct answer:/)).toHaveCount(0);
    expect(calls).toEqual(["GET"]);
  } finally {
    await other.close();
  }
});

test("an internal pointer action survives summary blur and an outside action dismisses settings", async ({page,learnerEmail})=>{
  await signIn(page,learnerEmail);
  await open(page);
  await page.getByLabel("Text-only portraits").check();
  await menu(page).focus();
  // WebKit moves focus to body on pointer down before dispatching click.
  await save(page).evaluate(button=>button.addEventListener("mousedown", event=>{
    event.preventDefault();
    if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
  },{once:true}));
  await save(page).click();
  await expect(panel(page).getByRole("status")).toHaveText("Preferences saved.");
  await page.getByRole("heading",{name:"Account",exact:true}).click();
  await expect(panel(page)).not.toBeVisible();
});
