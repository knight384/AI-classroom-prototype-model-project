import { createHash } from "node:crypto";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import type { ReactNode } from "react";

import { AuthShell } from "@/components/auth-shell";
import { WorkspaceShell } from "@/components/workspace/shell";
import { authServer } from "@/lib/auth-server";

export const dynamic = "force-dynamic";

export default async function WorkspaceLayout({ children }: { children: ReactNode }) {
  const auth = await authServer();
  if (!auth) return <AuthShell title="Learning workspace"><p role="status">Authentication configuration is required.</p></AuthShell>;
  const { data } = await auth.client.auth.getClaims();
  if (!data?.claims.sub) redirect("/auth/login");
  const value = (await cookies()).get("classroom-theme")?.value;
  const scope = createHash("sha256").update(data.claims.sub).digest("hex");
  return <WorkspaceShell key={scope} scope={scope} initialTheme={value === "dark" || value === "light" ? value : "system"}>{children}</WorkspaceShell>;
}