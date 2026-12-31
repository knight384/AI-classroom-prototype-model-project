import type { NextConfig } from "next";

import { PHASE_DEVELOPMENT_SERVER, PHASE_PRODUCTION_BUILD } from "next/constants";

const config: NextConfig = {
  async headers() {
    return [{ source: "/portraits/:path*", headers: [
      { key: "Cache-Control", value: "private, no-store" },
      { key: "X-Content-Type-Options", value: "nosniff" },
    ] }];
  },
  logging: { incomingRequests: { ignore: [/^\/auth\//, /^\/account(?:\?|$)/] }, serverFunctions: false },
  experimental: { serverActions: { bodySizeLimit: "16kb" } },
};

export default async function approvedConfig(phase: string) {
  if (phase === PHASE_PRODUCTION_BUILD || phase === PHASE_DEVELOPMENT_SERVER) {
    const { admit } = await import("./src/lib/portrait-admission.ts");
    const { catalog } = await import("./src/lib/guides.generated.ts");
    const { default: pack } = await import("./src/lib/portrait-pack.json");
    // No artwork approved. Change only with the reviewed release and its public manifest.
    await admit("public/portraits", pack, catalog.entries, "");
  }
  return config;
}
