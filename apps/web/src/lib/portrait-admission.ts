import { createHash } from "node:crypto";
import { lstatSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { resolveStill, validStill, type GuideKey, type Still, type Expression } from "./portrait-policy.ts";

export function digest(data: Buffer | string) {
  return createHash("sha256").update(data).digest("hex");
}

// Called only by the build. A separate reviewed pin binds all public fields and content hashes.
export async function admit(root: string, pack: {schema: number; assets: Still[]},
  guides: readonly GuideKey[], pin: string, now = Date.now()) {
  const deny = () => { throw new Error("Unapproved portrait release"); };
  if (pack.schema !== 1 || !Array.isArray(pack.assets) || Object.keys(pack).length !== 2) deny();
  if (pack.assets.length && digest(JSON.stringify(pack)) !== pin) deny();
  if (lstatSync(root, {throwIfNoEntry:false})?.isSymbolicLink()) deny();
  const files = new Set(lstatSync(root, {throwIfNoEntry:false}) ? readdirSync(root) : []);
  const seen = new Set<string>();
  const fields = "authorization available bytes character collection credit expires expression fallback height id mime path sha256 version width";
  for (const a of pack.assets) {
    if (Object.keys(a).sort().join(" ") !== fields) deny();
    if (!validStill(a, now) || seen.has(a.id) || !files.delete(a.path.slice(11))) deny();
    seen.add(a.id);
    const guide = guides.find(g => g.collection === a.collection && g.id === a.character);
    if (!guide || resolveStill(pack.assets, guide, a.expression as Expression, now) !== a) deny();
    if (!Number.isSafeInteger(now)) deny();
    const path = join(root, a.path.slice(11));
    const stat = lstatSync(path);
    if (!stat.isFile() || stat.size !== a.bytes || stat.nlink !== 1) deny();
    const bytes = readFileSync(path);
    if (digest(bytes) !== a.sha256) deny();
    const png = a.mime === "image/png";
    if (png ? bytes.subarray(0,8).toString("hex") !== "89504e470d0a1a0a"
      : bytes.toString("ascii",0,4) !== "RIFF" || bytes.toString("ascii",8,12) !== "WEBP"
        || bytes.readUInt32LE(4) + 8 !== bytes.length) deny();
    // Closed raster grammar. No embedded metadata, external references or animation.
    for (let offset = png ? 8 : 12; offset < bytes.length;) {
      const chunk = bytes.toString("latin1", offset + (png ? 4 : 0), offset + (png ? 8 : 4));
      if (!(png ? ["IHDR","IDAT","IEND"] : ["VP8X","ALPH","VP8 ","VP8L"]).includes(chunk)) deny();
      const size = png ? bytes.readUInt32BE(offset) : bytes.readUInt32LE(offset + 4);
      offset += size + (png ? 12 : 8 + size % 2);
      if (offset > bytes.length || (png && (chunk === "IEND") !== (offset === bytes.length))) deny();
    }
    const sharp = (await import("sharp")).default;
    const image = sharp(bytes, { limitInputPixels: 256 * 256, failOn: "warning" });
    const meta = await image.metadata();
    if (meta.format !== a.mime.slice(6) || !meta.hasAlpha || meta.width !== a.width ||
        meta.height !== a.height || (meta.pages ?? 1) !== 1) deny();
    await image.raw().toBuffer();
  }
  if (files.size) deny();
}
