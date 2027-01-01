import { type NextRequest, NextResponse } from "next/server";

import { authServer, ordinarySession, recoveryBinding } from "@/lib/auth-server";

export async function GET(request: NextRequest, context: RouteContext<"/auth/callback/[purpose]">) {
  const { purpose } = await context.params;
  const reply = (path: string) => new NextResponse(null, {
    status: 303,
    headers: { Location: path, "Cache-Control": "private, no-store", "Referrer-Policy": "no-referrer" },
  });
  const invalid = () => reply("/auth/login?notice=expired");
  const params = request.nextUrl.searchParams;
  const code = params.get("code");
  const flowId = params.get("sb_flow_id");
  if (!code || code.length > 512 || params.getAll("code").length !== 1 ||
      params.getAll("sb_flow_id").length > 1 || !["confirm", "recovery"].includes(purpose) ||
      (flowId !== null && !/^[A-Za-z0-9_-]{8,64}$/.test(flowId))) return invalid();

  const auth = await authServer("new");
  if (!auth) return invalid();
  const exchanged = await auth.client.auth.exchangeCodeForSession(code, { flowId: flowId ?? undefined });
  if (exchanged.error || !exchanged.data.session) return invalid();
  const recovery = "redirectType" in exchanged.data && exchanged.data.redirectType === "recovery";
  if (recovery !== (purpose === "recovery")) return invalid();
  const { data } = await auth.client.auth.getClaims(exchanged.data.session.access_token);
  if (!data?.claims.sub || data.claims.sub !== exchanged.data.user?.id) return invalid();
  const binding = recoveryBinding(data.claims);
  if (recovery) {
    if (!binding || !auth.install(binding)) return invalid();
    return reply("/auth/reset");
  }
  if (!ordinarySession(data.claims) || !auth.install()) return invalid();
  return reply("/account");
}
