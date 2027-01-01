import { cookies, headers } from "next/headers";
import type { CookieOptions } from "@supabase/ssr";

import { ambiguousCookies, authConfig, recoveryCookie, sessionCookies, sessionSelector, supabaseClient } from "@/lib/supabase";

type Mode = "active" | "new" | "reset";

export async function authServer(mode: Mode = "active") {
  const config = authConfig();
  if (!config || ambiguousCookies((await headers()).get("cookie"))) return null;
  const jar = await cookies();
  const projectUrl = config.url;
  const generation = mode === "new" ? crypto.randomUUID() : undefined;
  const options = { path: "/", httpOnly: true, secure: config.secure, sameSite: "lax" as const };
  const pending = new Map<string, { value: string; options: CookieOptions }>();
  const client = supabaseClient(config, sessionCookies({
    getAll: () => jar.getAll(),
    setAll: (entries) => {
      for (const entry of entries) {
        if (generation && entry.name.startsWith(generation + "-")) {
          // Never install a callback session until its purpose has been checked.
          pending.set(entry.name, entry);
          continue;
        }
        try {
          jar.set(entry.name, entry.value, entry.options);
        } catch {
          // Server Components are read-only. The proxy persists refreshed cookies.
        }
      }
    },
  }, mode, generation));

  function clear() {
    const project = "sb-" + new URL(projectUrl).hostname.split(".")[0] + "-auth-token";
    for (const { name } of jar.getAll()) {
      const plain = name.replace(/^(?:reset-)?[a-f0-9-]{36}-/, "");
      if (plain.startsWith(project) && (isSessionCookie(name) || name.endsWith("code-verifier"))) {
        jar.set(name, "", { ...options, maxAge: 0 });
      }
    }
    jar.set(recoveryCookie, "", { ...options, maxAge: 0 });
    jar.set(sessionSelector, "out", { ...options, maxAge: 34560000 });
  }

  function install(recovery?: string) {
    if (!generation || ![...pending.values()].some(item => item.value)) return false;
    clear();
    for (const [name, item] of pending) {
      jar.set(recovery ? "reset-" + name : name, item.value, recovery ? { ...item.options, maxAge: 600 } : item.options);
    }
    jar.set(sessionSelector, (recovery ? "reset-" : "active-") + generation,
      { ...options, maxAge: recovery ? 600 : 34560000 });
    if (recovery) jar.set(recoveryCookie, recovery, { ...options, maxAge: 600 });
    return true;
  }

  async function identity() {
    const result = await client.auth.getClaims();
    if (mode !== "reset" && result.data && !ordinarySession(result.data.claims)) {
      return { data: null, error: null };
    }
    return result;
  }

  return { config, jar, client, clear, install, identity };
}

// Never authorize a recovery bearer through ordinary pages or the gateway,
// even if a client copies its value into a different cookie namespace.
export function ordinarySession(claims: { amr?: unknown }) {
  const methods = claims.amr;
  return methods === undefined || (Array.isArray(methods) && methods.every(entry => {
    const method = typeof entry === "string" ? entry : entry?.method;
    return typeof method === "string" && method.length > 0 && method !== "recovery";
  }));
}

function isSessionCookie(name: string) {
  return /^(?:(?:reset-)?[a-f0-9-]{36}-)?sb-[\w-]+-auth-token(?:\.\d+)?$/.test(name);
}

export function recoveryBinding(claims: {
  sub?: string; session_id?: unknown; amr?: unknown;
}, now = Math.floor(Date.now() / 1000)) {
  if (!claims.sub || typeof claims.session_id !== "string" || !claims.session_id ||
      !Array.isArray(claims.amr)) return null;
  const event = claims.amr.find(item => item?.method === "recovery" &&
    Number.isSafeInteger(item.timestamp) && item.timestamp <= now && now - item.timestamp < 600);
  return event ? [claims.sub, claims.session_id, event.timestamp].join(".") : null;
}
