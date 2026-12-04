"use server";

import { headers } from "next/headers";
import { redirect } from "next/navigation";

import { type AuthMode, type FormState, classroomReturnPath, isAuthMode, isSameOrigin, validateFields } from "@/lib/auth-policy";
import { authServer } from "@/lib/auth-server";
import { recoveryCookie } from "@/lib/supabase";

export async function authenticate(mode: AuthMode, _previous: FormState, data: FormData): Promise<FormState> {
  const auth = await authServer();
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
    if (error) return { error: "Unable to sign in. Check your credentials or email confirmation." };
    auth.jar.delete(recoveryCookie);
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
  if (!verified?.claims.sub || auth.jar.get(recoveryCookie)?.value !== verified.claims.sub) {
    return { error: "The recovery session expired. Request another reset link." };
  }
  const { error } = await auth.client.auth.updateUser({ password });
  if (error) return { error: "Unable to change the password. Choose a different password or request another link." };
  auth.jar.delete(recoveryCookie);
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
  const { error } = await auth.client.auth.signOut({ scope: "local" });
  if (error) return { error: "Unable to sign out. Try again." };
  auth.jar.delete(recoveryCookie);
  redirect("/auth/login");
}
