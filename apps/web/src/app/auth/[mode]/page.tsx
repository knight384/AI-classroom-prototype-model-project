import Link from "next/link";
import { notFound, redirect } from "next/navigation";

import { AuthForm } from "@/components/auth-form";
import { AuthShell } from "@/components/auth-shell";
import { isAuthMode } from "@/lib/auth-policy";
import { authServer } from "@/lib/auth-server";
import { recoveryCookie } from "@/lib/supabase";

const heading = { login: "Sign in", register: "Create an account", forgot: "Reset your password", reset: "Set a new password" };

export default async function AuthPage({ params, searchParams }: PageProps<"/auth/[mode]">) {
  const { mode } = await params;
  if (!isAuthMode(mode)) notFound();
  const auth = await authServer();
  if (!auth) {
    return <AuthShell title={heading[mode]}><p role="status">Authentication configuration is required.</p></AuthShell>;
  }
  const { data } = await auth.client.auth.getClaims();
  const subject = data?.claims.sub;
  if (subject && mode !== "reset") redirect("/account");
  const canReset = subject && auth.jar.get(recoveryCookie)?.value === subject;
  const signupsOpen = process.env.APP_ENV === "development" && process.env.AUTH_ENABLE_TEST_SIGNUPS === "true";
  const notice = (await searchParams).notice;
  return (
    <AuthShell title={heading[mode]}>
      {notice === "expired" && <p role="alert">The link is invalid or expired. Request a new link.</p>}
      {mode === "reset" && !canReset ? (
        <p role="alert">Your recovery session expired. <Link className="underline" href="/auth/forgot">Request a new link</Link>.</p>
      ) : mode === "register" && !signupsOpen ? (
        <p role="status">Registration is closed.</p>
      ) : <AuthForm key={mode} mode={mode} />}
      <nav aria-label="Account options" className="flex flex-wrap gap-4 text-sm font-semibold text-red-800">
        {mode !== "login" && <Link className="underline" href="/auth/login">Sign in</Link>}
        {mode === "login" && <Link className="underline" href="/auth/forgot">Forgot password?</Link>}
        {mode === "login" && signupsOpen && <Link className="underline" href="/auth/register">Create test account</Link>}
      </nav>
    </AuthShell>
  );
}
