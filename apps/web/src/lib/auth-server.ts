import { cookies } from "next/headers";

import { authConfig, supabaseClient } from "@/lib/supabase";

export async function authServer() {
  const config = authConfig();
  if (!config) return null;
  const jar = await cookies();
  return {
    config,
    jar,
    client: supabaseClient(config, {
      getAll: () => jar.getAll(),
      setAll: (entries) => {
        try {
          for (const { name, value, options } of entries) jar.set(name, value, options);
        } catch {
          // Server Components are read-only. The proxy persists refreshed cookies.
        }
      },
    }),
  };
}
