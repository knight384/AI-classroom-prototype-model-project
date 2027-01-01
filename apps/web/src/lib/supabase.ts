import { createServerClient } from "@supabase/ssr";

export function authConfig() {
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY?.trim();
  try {
    const url = new URL(process.env.NEXT_PUBLIC_SUPABASE_URL ?? "");
    const site = new URL(process.env.AUTH_APP_ORIGIN ?? "");
    if (
      url.protocol !== "https:" || url.href !== url.origin + "/" ||
      !key?.startsWith("sb_publishable_") ||
      site.href !== site.origin + "/" ||
      (site.protocol !== "https:" &&
        !(process.env.APP_ENV === "development" && site.protocol === "http:" && ["localhost", "127.0.0.1"].includes(site.hostname)))
    ) return null;
    return { url: url.origin, key, origin: site.origin, secure: site.protocol === "https:" };
  } catch {
    return null;
  }
}

type AuthConfig = NonNullable<ReturnType<typeof authConfig>>;
type CookieAdapter = Parameters<typeof createServerClient>[2]["cookies"];

const safeErrorCodes = new Set([
  "bad_jwt", "email_not_confirmed", "invalid_credentials", "otp_expired",
  "refresh_token_already_used", "refresh_token_not_found", "session_not_found",
  "user_already_exists", "user_banned", "user_not_found", "weak_password",
]);

const authFetch: typeof fetch = async (input, init) => {
  try {
    const response = await fetch(input, {
      ...init,
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });
    if (response.ok) return response;
    const details = await response.json().catch(() => null);
    const code = details?.error_code ?? details?.code;
    return Response.json({
      message: "Authentication request failed.",
      error_code: safeErrorCodes.has(code) ? code : "auth_request_failed",
    }, { status: response.status });
  } catch {
    throw new TypeError("Authentication service is unavailable.");
  }
};

export function supabaseClient(config: AuthConfig, cookies: CookieAdapter) {
  return createServerClient(config.url, config.key, {
    cookies,
    cookieOptions: { httpOnly: true, secure: config.secure, sameSite: "lax", path: "/" },
    global: { fetch: authFetch },
  });
}

export const recoveryCookie = "classroom-password-recovery";

export const sessionSelector = "classroom-session";

// Only explicit authentication changes the selector. Late refresh writes target
// their original generation, never the next learner's cookie names.
export function sessionCookies(adapter: Pick<CookieAdapter, "getAll" | "setAll">,
  mode: "active" | "new" | "reset" = "active", generation?: string): CookieAdapter {
  const token = /^sb-[\w-]+-auth-token(?:\.\d+)?$/;
  let prefix = "";
  return {
    async getAll() {
      const all = await adapter.getAll() ?? [];
      const selected = all.find(item => item.name === sessionSelector)?.value;
      const current = selected?.match(/^(active|reset)-([a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12})$/);
      const legacy = selected === undefined && mode === "active";
      const selectedPrefix = current?.[1] === mode ? (mode === "reset" ? "reset-" : "") + current[2] + "-" : "";
      prefix = generation ? generation + "-" : selectedPrefix;
      return all.flatMap(({ name, value }) => {
        if (name.includes("code-verifier")) return [{ name, value }];
        if (!legacy && !prefix) return [];
        if (!name.startsWith(prefix) || !token.test(name.slice(prefix.length))) return [];
        return [{ name: name.slice(prefix.length), value }];
      });
    },
    async setAll(entries, headers) {
      await adapter.setAll?.(entries.map(entry => token.test(entry.name)
        ? { ...entry, name: prefix + entry.name } : entry), headers);
    },
  };
}

// Check the unparsed header before the framework collapses duplicate keys.
export function ambiguousCookies(raw: string | null) {
  const names = new Set<string>();
  for (const pair of raw?.split(";") ?? []) {
    const name = pair.split("=", 1)[0].trim();
    if (name !== sessionSelector && name !== recoveryCookie &&
        !/^(?:(?:reset-)?[a-f0-9-]{36}-)?sb-/.test(name)) continue;
    if (names.has(name) || !pair.includes("=")) return true;
    const chunk = name.match(/^(.*-auth-token)(?:\.(.*))?$/);
    if (chunk && chunk[2] !== undefined && !/^(0|[1-9]\d*)$/.test(chunk[2])) return true;
    names.add(name);
  }
  for (const name of names) {
    const part = name.match(/^(.*-auth-token)\.(\d+)$/);
    if (part && (names.has(part[1]) || (part[2] !== "0" && !names.has(part[1] + "." + (Number(part[2]) - 1))))) {
      return true;
    }
  }
  return false;
}
