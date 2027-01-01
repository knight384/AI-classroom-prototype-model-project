import { createHash } from "node:crypto";
import Link from "next/link";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { LogoutForm } from "@/components/auth-form";
import { WorkspaceShell } from "@/components/workspace/shell";
import { AuthShell } from "@/components/auth-shell";
import { authServer } from "@/lib/auth-server";
import type { components } from "@/types/api.generated";

export const dynamic = "force-dynamic";

async function getAccount(token: string, subject: string) {
  try {
    const base = new URL(process.env.BACKEND_API_URL ?? "");
    if (base.username || base.password ||
        (base.protocol !== "https:" && !(base.protocol === "http:" &&
          ["localhost", "127.0.0.1"].includes(base.hostname)))) return "unavailable";
    const response = await fetch(new URL("/v1/me", base), {
      headers: { Authorization: "Bearer " + token },
      cache: "no-store", redirect: "error", signal: AbortSignal.timeout(5000),
    });
    if (response.status === 403) return "inactive";
    if (response.status === 401) return "invalid";
    if (!response.ok) return "unavailable";
    const account: components["schemas"]["LearnerAccount"] = await response.json();
    return account.learner_id === subject && account.status === "active" ? "active" : "unavailable";
  } catch {
    return "unavailable";
  }
}

export default async function AccountPage() {
  const auth = await authServer();
  if (!auth) return <AuthShell title="Account"><p role="status">Authentication configuration is required.</p></AuthShell>;
  const { data } = await auth.client.auth.getClaims();
  if (!data?.claims.sub) redirect("/auth/login");
  const { data: session } = await auth.client.auth.getSession();
  if (!session.session?.access_token) redirect("/auth/login");
  const status = await getAccount(session.session.access_token, data.claims.sub);
  const messages = {
    active: "Your learner account is active.",
    inactive: "Account access is disabled.",
    invalid: "The API could not verify this session. Sign out and try again.",
    unavailable: "Account verification is temporarily unavailable.",
  };
  const theme = (await cookies()).get("classroom-theme")?.value;
  const scope = createHash("sha256").update(data.claims.sub).digest("hex");
  return <WorkspaceShell key={scope} scope={status === "active" ? scope : undefined} initialTheme={theme === "light" || theme === "dark" ? theme : "system"}>
    <section className="surface grid max-w-xl justify-items-start gap-4 p-6 sm:p-8">
      <h1 className="text-3xl font-bold">Account</h1>
      {status === "active" && typeof data.claims.email === "string" &&
        <p className="max-w-full wrap-anywhere">Signed in as <strong>{data.claims.email}</strong></p>}
      <p role="status">{messages[status]}</p>
      {status === "active" && <Link className="control" href="/dashboard">Learning dashboard</Link>}
      <div className="grid gap-2 border-t border-border pt-4">
        <h2 className="text-xl font-bold">Preferences</h2>
        <p>Open Account menu to save your guide and narration settings. Theme stays on this browser.</p>
      </div>
      <LogoutForm />
    </section>
  </WorkspaceShell>;
}
