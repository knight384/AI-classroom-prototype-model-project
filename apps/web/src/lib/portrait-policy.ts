import type { catalog } from "./guides.generated";

export type GuideKey = { collection: string; id: string };
export type GuideState = (typeof catalog.states)[number];
export const expressions = ["neutral", "listening", "waiting", "explaining", "questioning", "feedback", "unavailable"] as const;
export type Expression = (typeof expressions)[number];
export type Still = {
  id: string; collection: string; character: string; version: string; expression: string;
  path: string; mime: string; width: number; height: number; bytes: number;
  sha256: string; fallback: string | null; credit: string; expires: number;
  available: boolean; authorization: string;
};

export function expressionFor(state: GuideState, feedback = false): Expression {
  if (state === "pending") return "waiting";
  if (state === "listening" || state === "explaining" || state === "questioning") return state;
  if (state === "error" || state === "unavailable") return "unavailable";
  if (state === "reviewing" && feedback) return "feedback";
  return "neutral";
}

export function validStill(a: Still, now: number) {
  return a.available === true && a.authorization === "approved" && Number.isSafeInteger(a.expires)
    && a.expires > now && [a.id, a.collection, a.character, a.version].every(v =>
      typeof v === "string" && /^[a-z0-9][a-z0-9-]{0,63}$/.test(v))
    && expressions.some(e => e === a.expression)
    && (a.mime === "image/webp" || a.mime === "image/png")
    && /^[a-f0-9]{64}$/.test(a.sha256)
    && a.path === "/portraits/" + a.sha256 + (a.mime === "image/webp" ? ".webp" : ".png")
    && Number.isInteger(a.width) && a.width === a.height && a.width >= 40 && a.width <= 256
    && Number.isInteger(a.bytes) && a.bytes > 0 && a.bytes <= 60 * 1024
    && typeof a.credit === "string" && a.credit.trim().length > 0 && a.credit.length <= 160;
}

export function resolveStill(assets: readonly Still[], guide: GuideKey, expression: Expression, now: number) {
  const match = (a: Still) => a.collection === guide.collection && a.character === guide.id;
  const neutral = assets.find(a => match(a) && a.expression === "neutral");
  if (!neutral || neutral.fallback !== null || !validStill(neutral, now)) return;
  if (expression === "neutral") return neutral;
  const variant = assets.find(a => match(a) && a.expression === expression);
  if (!variant) return neutral;
  if (validStill(variant, now) && variant.version === neutral.version &&
    variant.width === neutral.width && variant.fallback === neutral.id) return variant;
}
