"use client";

import { withdrawn } from "@/lib/withdrawal";
import { useActionState, useEffect, useRef, useState } from "react";

import { authenticate, logout } from "@/app/auth/actions";
import type { AuthMode, FormState } from "@/lib/auth-policy";

const titles = { login: "Sign in", register: "Create account", forgot: "Send reset link", reset: "Set new password" };
const button = "action";
const field = "field w-full";

function Feedback({ state, id }: { state: FormState; id?: string }) {
  return (
    <>
      {state.error && <p id={id} tabIndex={-1} role="alert" className="text-sm font-medium text-primary">{state.error}</p>}
      {state.success && <p role="status" className="text-sm text-muted-foreground">{state.success}</p>}
    </>
  );
}

export function AuthForm({ mode, next }: { mode: AuthMode; next?: string }) {
  const [visible, setVisible] = useState(false);
  const [state, action, pending] = useActionState(authenticate.bind(null, mode), {});
  const form = useRef<HTMLFormElement>(null);
  useEffect(() => {
    if (state.error) {
      form.current?.querySelector<HTMLElement>("#auth-error")?.focus();
    }
  }, [state]);
  return (
    <form ref={form} onSubmit={() => setVisible(false)} action={action} aria-busy={pending} className="grid gap-4">
      {next && <input type="hidden" name="next" value={next} />}
      {mode !== "reset" && (
        <label className="grid gap-1 text-sm font-semibold">
          Email
          <input name="email" type="email" autoComplete="email" required maxLength={254} aria-invalid={state.error ? true : undefined} aria-describedby={state.error ? "auth-error" : undefined} className={field} />
        </label>
      )}
      {mode !== "forgot" && (
        <section className="grid gap-1">
          <label htmlFor="password" className="text-sm font-semibold">Password</label>
          <input
            id="password" name="password" required type={visible ? "text" : "password"}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            minLength={mode === "login" ? undefined : 8} maxLength={72} aria-invalid={state.error ? true : undefined} aria-describedby={state.error ? "auth-error" : undefined} className={field}
          />
          <button
            type="button" aria-pressed={visible} onClick={() => setVisible(!visible)}
            className="quiet justify-self-start text-sm"
          >
            {visible ? "Hide password" : "Show password"}
          </button>
        </section>
      )}
      <Feedback state={state} id="auth-error" />
      <button type="submit" className={button} disabled={pending}>
        {pending ? "Please wait…" : titles[mode]}
      </button>
    </form>
  );
}

export function LogoutForm() {
  const [state, action, pending] = useActionState(logout, {});
  return (
    <form action={action} onSubmit={() => withdrawn("session-ended")} className="grid gap-3" aria-busy={pending}>
      <Feedback state={state} />
      <button type="submit" disabled={pending} className={button}>
        {pending ? "Signing out…" : "Sign out"}
      </button>
    </form>
  );
}
