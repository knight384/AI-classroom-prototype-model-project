"use client";

import { useActionState, useState } from "react";

import { authenticate, logout } from "@/app/auth/actions";
import type { AuthMode, FormState } from "@/lib/auth-policy";

const titles = { login: "Sign in", register: "Create account", forgot: "Send reset link", reset: "Set new password" };
const button = "rounded-lg bg-red-800 px-4 py-3 font-semibold text-white transition-colors hover:bg-red-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-800 disabled:opacity-60";
const field = "w-full rounded-lg border border-stone-300 bg-white px-3 py-2.5 text-stone-900 focus-visible:outline-2 focus-visible:outline-red-800";

function Feedback({ state }: { state: FormState }) {
  return (
    <>
      {state.error && <p role="alert" className="text-sm font-medium text-red-800">{state.error}</p>}
      {state.success && <p role="status" className="text-sm text-stone-700">{state.success}</p>}
    </>
  );
}

export function AuthForm({ mode }: { mode: AuthMode }) {
  const [visible, setVisible] = useState(false);
  const [state, action, pending] = useActionState(authenticate.bind(null, mode), {});
  return (
    <form action={action} aria-busy={pending} className="grid gap-4">
      {mode !== "reset" && (
        <label className="grid gap-1 text-sm font-semibold">
          Email
          <input name="email" type="email" autoComplete="email" required maxLength={254} className={field} />
        </label>
      )}
      {mode !== "forgot" && (
        <section className="grid gap-1">
          <label htmlFor="password" className="text-sm font-semibold">Password</label>
          <input
            id="password" name="password" required type={visible ? "text" : "password"}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            minLength={mode === "login" ? undefined : 8} maxLength={72} className={field}
          />
          <button
            type="button" aria-pressed={visible} onClick={() => setVisible(!visible)}
            className="justify-self-start rounded px-1 py-1 text-sm font-semibold text-red-800 focus-visible:outline-2"
          >
            {visible ? "Hide password" : "Show password"}
          </button>
        </section>
      )}
      <Feedback state={state} />
      <button type="submit" className={button} disabled={pending}>
        {pending ? "Please wait…" : titles[mode]}
      </button>
    </form>
  );
}

export function LogoutForm() {
  const [state, action, pending] = useActionState(logout, {});
  return (
    <form action={action} className="grid gap-3" aria-busy={pending}>
      <Feedback state={state} />
      <button type="submit" disabled={pending} className={button}>
        {pending ? "Signing out…" : "Sign out"}
      </button>
    </form>
  );
}
