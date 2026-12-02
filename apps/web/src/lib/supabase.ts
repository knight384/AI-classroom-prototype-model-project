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
        !(site.protocol === "http:" && ["localhost", "127.0.0.1"].includes(site.hostname)))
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
