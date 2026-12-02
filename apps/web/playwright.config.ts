import { defineConfig } from "@playwright/test";

const port = Number(process.env.AUTH_TEST_PORT ?? 3327);
const origin = `http://127.0.0.1:${port}`;

export default defineConfig({
  testDir: "./tests/browser",
  use: {
    baseURL: origin,
    channel: process.env.PLAYWRIGHT_BROWSER_CHANNEL || undefined,
  },
  webServer: process.env.AUTH_TEST_EXTERNAL_SERVER === "1" ? undefined : {
    command: `node ./node_modules/next/dist/bin/next start -H 127.0.0.1 -p ${port}`,
    url: origin,
    env: {
      NODE_OPTIONS: "--import ./tests/browser/provider.mjs",
      AUTH_APP_ORIGIN: origin,
      APP_ENV: "development",
      AUTH_ENABLE_TEST_SIGNUPS: "true",
      NEXT_PUBLIC_SUPABASE_URL: "https://auth.classroom.invalid",
      NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: "sb_publishable_browser_test",
      BACKEND_API_URL: "https://api.classroom.invalid",
    },
  },
});
