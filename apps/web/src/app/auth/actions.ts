"use server";

import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { type AuthMode, type FormState, classroomReturnPath, isAuthMode, isSameOrigin, validateFields } from "@/lib/auth-policy";
import { authServer, ordinarySession, recoveryBinding } from "@/lib/auth-server";
import { recoveryCookie, sessionSelector } from "@/lib/supabase";

export async function authenticate(mode: AuthMode, _previous: FormState, data: FormData): Promise<FormState> {
  const auth = await authServer(mode === "login" || mode === "register" ? "new" : mode === "reset" ? "reset" : "active");
  if (!auth) return { error: "Authentication configuration is required." };
  if (!isAuthMode(mode) || !isSameOrigin((await headers()).get("origin"), auth.config.origin)) {
    return { error: "This request could not be verified." };
  }
  const fields = validateFields(mode, data);
  if ("error" in fields) return { error: fields.error };
  const { email, password } = fields;
  const callback = (purpose: string) => new URL("/auth/callback/" + purpose, auth.config.origin).href;
  if (mode === "login") {
    const { error } = await auth.client.auth.signInWithPassword({ email, password });
    if (error || !auth.install()) return { error: "Unable to sign in. Check your credentials or email confirmation." };
    redirect(classroomReturnPath(data.get("next")) ?? "/account");
  }
  if (mode === "register") {
    if (!registrationEnabled()) return { error: "Registration is closed." };
    const { data, error } = await auth.client.auth.signUp({
      email, password, options: { emailRedirectTo: callback("confirm") },
    });
    if (data.session) await auth.client.auth.signOut({ scope: "local" });
    if (error && (!error.status || error.status >= 500 || error.status === 429)) {
      return { error: "Unable to send instructions right now. Try again later." };
    }
    return { success: "If this address can register, check your email for the confirmation link." };
  }
  if (mode === "forgot") {
    const { error } = await auth.client.auth.resetPasswordForEmail(email, { redirectTo: callback("recovery") });
    if (error && (!error.status || error.status >= 500 || error.status === 429)) {
      return { error: "Unable to send instructions right now. Try again later." };
    }
    return { success: "If the account exists, check your email for a reset link." };
  }
  const { data: verified } = await auth.client.auth.getClaims();
  const binding = verified && recoveryBinding(verified.claims);
  const selector = auth.jar.get(sessionSelector)?.value;
  if (!binding || !selector?.startsWith("reset-") || auth.jar.get(recoveryCookie)?.value !== binding) {
    return { error: "The recovery session expired. Request another reset link." };
  }
  const { error } = await auth.client.auth.updateUser({ password });
  if (error) return { error: "Unable to change the password. Choose a different password or request another link." };
  // A password change does not convert the recovery bearer into an ordinary session.
  auth.clear();
  const fresh = await authServer("new");
  const address = verified.claims.email;
  if (!fresh || !address) redirect("/auth/login");
  const login = await fresh.client.auth.signInWithPassword({ email: address, password });
  if (!login.data.session) redirect("/auth/login");
  const { data: identity } = await fresh.client.auth.getClaims(login.data.session.access_token);
  if (!identity || identity.claims.sub !== verified.claims.sub || !ordinarySession(identity.claims) || !fresh.install()) {
    redirect("/auth/login");
  }
  redirect("/account");
}

function registrationEnabled() {
  return process.env.APP_ENV === "development" && process.env.AUTH_ENABLE_TEST_SIGNUPS === "true";
}

export async function logout(): Promise<FormState> {
  const auth = await authServer();
  if (!auth || !isSameOrigin((await headers()).get("origin"), auth.config.origin)) {
    return { error: "This request could not be verified." };
  }
  let unconfirmed = true;
  try {
    const result = await auth.client.auth.signOut({ scope: "local" });
    unconfirmed = Boolean(result.error);
  } catch {
    // A transport or SDK exception must not prevent local withdrawal.
  }
  auth.clear();
  if (unconfirmed) redirect("/auth/login?notice=local-only");
  redirect("/auth/login");
}
