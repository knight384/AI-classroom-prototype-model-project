import type { NextConfig } from "next";

const config: NextConfig = {
  logging: { incomingRequests: { ignore: [/^\/auth\//, /^\/account(?:\?|$)/] }, serverFunctions: false },
  experimental: { serverActions: { bodySizeLimit: "16kb" } },
};

export default config;
