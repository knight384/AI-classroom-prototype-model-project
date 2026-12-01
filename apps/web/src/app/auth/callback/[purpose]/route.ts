import { type NextRequest, NextResponse } from "next/server";

import { authServer } from "@/lib/auth-server";
import { recoveryCookie } from "@/lib/supabase";

export async function GET(request: NextRequest, context: RouteContext<"/auth/callback/[purpose]">) {
  const { purpose } = await context.params;
  const auth = await authServer();
  const reply = (path: string) => new NextResponse(null, {
    status: 303,
    headers: { Location: path, "Cache-Control": "private, no-store", "Referrer-Policy": "no-referrer" },
  });
  const code = request.nextUrl.searchParams.get("code");
  const flowId = request.nextUrl.searchParams.get("sb_flow_id");
  if (!auth || !code || code.length > 512 || !["confirm", "recovery"].includes(purpose) ||
      (flowId !== null && !/^[A-Za-z0-9_-]{8,64}$/.test(flowId))) {
    return reply("/auth/login?notice=expired");
  }
  const exchanged = await auth.client.auth.exchangeCodeForSession(code, { flowId: flowId ?? undefined });
  if (exchanged.error) return reply("/auth/login?notice=expired");
  if (purpose === "recovery") {
    if (!("redirectType" in exchanged.data) || exchanged.data.redirectType !== "recovery") {
      return reply("/auth/login?notice=expired");
    }
    const { data } = await auth.client.auth.getClaims();
    if (!data?.claims.sub) return reply("/auth/login?notice=expired");
    auth.jar.set(recoveryCookie, data.claims.sub, {
      path: "/", maxAge: 600, httpOnly: true, sameSite: "lax", secure: auth.config.secure,
    });
    return reply("/auth/reset");
  }
  return reply("/account");
}
