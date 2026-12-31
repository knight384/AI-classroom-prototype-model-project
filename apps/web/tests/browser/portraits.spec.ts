import { test, expect } from "@playwright/test";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import sharp from "sharp";
import ts from "typescript";
import { admit, digest } from "../../src/lib/portrait-admission";
import { expressionFor, resolveStill, type Still } from "../../src/lib/portrait-policy";

const guide = { collection: "synthetic", id: "test-person" };

function still(bytes: Buffer): Still {
  const sha256 = digest(bytes);
  return { id:"test-still", collection:guide.collection, character:guide.id, version:"v1",
    expression:"neutral", width:96, height:96, mime:"image/webp", path:"/portraits/" + sha256 + ".webp",
    bytes:bytes.length, sha256, credit:"Synthetic geometric fixture", expires:200, fallback:null,
    authorization:"approved", available:true };
}

test("T09 local raster admission is closed by default", async ({}, info) => {
  const root = info.outputPath("stills");
  mkdirSync(root, {recursive:true});
  const bytes = await sharp({create:{width:96,height:96,channels:4,background:"#99224488"}}).webp().toBuffer();
  const a = still(bytes);
  const file = join(root, a.path.slice(11));
  writeFileSync(file, bytes);
  const pack = {schema:1, assets:[a]};
  const pin = digest(JSON.stringify(pack));
  await admit(root, pack, [guide], pin, 100);
  await expect(admit(root, pack, [], pin, 100)).rejects.toThrow();
  await expect(admit(root, pack, [guide], "", 100)).rejects.toThrow();
  await expect(admit(root, pack, [guide], pin, 200)).rejects.toThrow();
  for (const invalid of [{path:"https://example.invalid/a"}, {path:"../file"}, {mime:"image/svg+xml"},
    {available:false}, {authorization:"revoked"}, {expression:"smiling"}, {version:".."},
    {width:95,height:95}, {bytes:65536}, {fallback:"unrelated"}, {script:"active"}]) {
    const changed = {schema:1, assets:[{...a, ...invalid}]};
    await expect(admit(root, changed, [guide], digest(JSON.stringify(changed)),100)).rejects.toThrow();
  }
  writeFileSync(file, Buffer.alloc(bytes.length));
  await expect(admit(root, pack, [guide], pin, 100)).rejects.toThrow();
  const bad = Buffer.from("<svg><script/></svg>");
  const invalid = still(bad);
  writeFileSync(join(root, invalid.path.slice(11)), bad);
  const disguised = {schema:1, assets:[invalid]};
  await expect(admit(root, disguised, [guide], digest(JSON.stringify(disguised)),100)).rejects.toThrow();
});

test("T09 collection, event and fallback resolution", () => {
  const a = still(Buffer.from("fixture"));
  expect(resolveStill([],guide,"neutral",100)).toBeUndefined();
  expect(resolveStill([a],{...guide,collection:"original"},"neutral",100)).toBeUndefined();
  expect(resolveStill([a],{...guide,id:"unknown"},"neutral",100)).toBeUndefined();
  expect(resolveStill([a],guide,"listening",100)).toBe(a);
  expect(resolveStill([{...a,authorization:"revoked"}],guide,"neutral",100)).toBeUndefined();
  expect(resolveStill([a],guide,"neutral",201)).toBeUndefined();
  expect(expressionFor("pending")).toBe("waiting");
  expect(expressionFor("listening")).toBe("listening");
  expect(expressionFor("reviewing")).toBe("neutral");
  expect(expressionFor("reviewing",true)).toBe("feedback");
  expect(expressionFor("speaking")).toBe("neutral");
});

test("T09 real decode, interruption, failure, disposal and missing graphics", async ({page}) => {
  // Run the production DOM adapter in an isolated document with no learner session.
  const js = ts.transpileModule(readFileSync("src/lib/portrait-frame.ts","utf8"), {
    compilerOptions: {target: ts.ScriptTarget.ES2022, module:ts.ModuleKind.ESNext},
  }).outputText;
  const bytes = await sharp({create:{width:96,height:96,channels:4,background:"#99224488"}}).webp().toBuffer();
  const a = still(bytes);
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  await page.route("https://synthetic.invalid/**", async route => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/") return route.fulfill({contentType:"text/html",body:"<button>Keep focus</button><span></span>"});
    if (path === "/slow") await gate;
    if (path === "/missing") return route.fulfill({status:404});
    return route.fulfill({contentType:"image/webp",body:bytes});
  });
  await page.goto("https://synthetic.invalid/");
  await page.addScriptTag({type:"module",content:js+";window.frameAdapter=createFrame(document.querySelector('span'))"});
  await page.getByRole("button").focus();
  type Host = Window & {frameAdapter: ReturnType<typeof import("../../src/lib/portrait-frame").createFrame>};
  const show = (path: string) => page.evaluate(({path,a}) =>
    (window as unknown as Host).frameAdapter.show({...a,path}), {path,a});
  const img = page.locator("span img");
  await show(a.path);
  await expect(img).toHaveAttribute("src",a.path);
  const slow = page.waitForRequest("**/slow");
  await show("/slow");
  await slow;
  await expect(img).toHaveAttribute("src",a.path);
  await show("/new");
  await expect(img).toHaveAttribute("src","/new");
  release();
  await expect(page.getByRole("button")).toBeFocused();
  await show("/missing");
  await expect(img).toHaveCount(0);
  await show(a.path);
  await expect(img).toHaveCount(1);
  await page.evaluate(() => {
    const frame = (window as unknown as Host).frameAdapter;
    frame.dispose();
    Object.defineProperty(HTMLImageElement.prototype,"decode",{value:undefined});
  });
  await show("/unavailable");
  await expect(img).toHaveCount(0);
  await expect(page.getByRole("button")).toBeFocused();
});
