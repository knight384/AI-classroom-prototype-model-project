import Link from "next/link";
import { notFound, redirect } from "next/navigation";

import { AuthForm } from "@/components/auth-form";
import { AuthShell } from "@/components/auth-shell";
import { classroomReturnPath, isAuthMode } from "@/lib/auth-policy";
import { authServer, recoveryBinding } from "@/lib/auth-server";
import { recoveryCookie } from "@/lib/supabase";

const heading = { login: "Sign in", register: "Create an account", forgot: "Reset your password", reset: "Set a new password" };

export default async function AuthPage({ params, searchParams }: PageProps<"/auth/[mode]">) {
  const { mode } = await params;
  if (!isAuthMode(mode)) notFound();
  const auth = await authServer(mode === "reset" ? "reset" : "active");
  if (!auth) {
    return <AuthShell title={heading[mode]}><p role="status">Authentication configuration is required.</p></AuthShell>;
  }
  const { data } = await auth.identity();
  const subject = data?.claims.sub;
  const query = await searchParams;
  const next = mode === "login" ? classroomReturnPath(query.next) : undefined;
  if (subject && mode !== "reset") redirect(next ?? "/account");
  const binding = data && recoveryBinding(data.claims);
  const canReset = binding && auth.jar.get(recoveryCookie)?.value === binding;
  const signupsOpen = process.env.APP_ENV === "development" && process.env.AUTH_ENABLE_TEST_SIGNUPS === "true";
  const notice = query.notice;
  return (
    <AuthShell title={heading[mode]}>
      {mode === "login" && query.next === "/exams/mock" && <p role="status">Sign in with the same account to resume. The exam clock continues while signed out.</p>}
      {mode === "login" && notice === "local-only" && <p role="alert">Signed out in this browser. The service could not confirm session revocation.</p>}
      {notice === "expired" && <p role="alert">The link is invalid or expired. Request a new link.</p>}
      {mode === "reset" && !canReset ? (
        <p role="alert">Your recovery session expired. <Link className="underline" href="/auth/forgot">Request a new link</Link>.</p>
      ) : mode === "register" && !signupsOpen ? (
        <p role="status">Registration is closed.</p>
      ) : <AuthForm key={mode} mode={mode} next={next} />}
      <nav aria-label="Account options" className="flex flex-wrap gap-4 text-sm font-semibold text-primary">
        {mode !== "login" && <Link className="underline" href="/auth/login">Sign in</Link>}
        {mode === "login" && <Link className="underline" href="/auth/forgot">Forgot password?</Link>}
        {mode === "login" && signupsOpen && <Link className="underline" href="/auth/register">Create test account</Link>}
      </nav>
    </AuthShell>
  );
}
