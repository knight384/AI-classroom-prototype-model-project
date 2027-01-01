import { type NextRequest, NextResponse } from "next/server";

import { ambiguousCookies, authConfig, sessionCookies, supabaseClient } from "@/lib/supabase";

export async function proxy(request: NextRequest) {
  const config = authConfig();
  let response = NextResponse.next({ request });
  if (config && !ambiguousCookies(request.headers.get("cookie")) && request.method === "GET" && !request.nextUrl.pathname.startsWith("/auth/callback/")) {
    const client = supabaseClient(config, sessionCookies({
      getAll: () => request.cookies.getAll(),
      setAll: (entries) => {
        for (const { name, value } of entries) request.cookies.set(name, value);
        response = NextResponse.next({ request });
        for (const { name, value, options } of entries) response.cookies.set(name, value, options);
      },
    }));
    await client.auth.getClaims();
  }
  response.headers.set("Cache-Control", "private, no-store");
  response.headers.set("Referrer-Policy", "no-referrer");
  response.headers.set("X-Frame-Options", "DENY");
  response.headers.set("X-Content-Type-Options", "nosniff");
  return response;
}

export const config = { matcher: ["/auth/:path*", "/account", "/dashboard", "/history", "/memory", "/study", "/tutor", "/notes", "/visuals", "/flashcards", "/classroom/:path*", "/exams/:path*"] };
