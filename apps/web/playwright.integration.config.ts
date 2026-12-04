import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { defineConfig } from "@playwright/test";

const external = process.env.BROWSER_EXTERNAL_SERVERS === "1";
const dir = external ? undefined : mkdtempSync(join(tmpdir(), "classroom-browser-"));
process.once("exit", () => {
  try {
    if (dir) rmSync(dir, { recursive: true, force: true });
  } catch {
    // Windows may briefly retain an open SQLite handle after child shutdown.
  }
});
const apiPort = Number(process.env.BROWSER_API_PORT ?? 8358);
const webPort = Number(process.env.BROWSER_WEB_PORT ?? 3358);
const api = "http://127.0.0.1:" + apiPort;
const origin = "http://127.0.0.1:" + webPort;

export default defineConfig({
  testDir: "./tests/integration",
  workers: 1,
  timeout: 90_000,
  use: { baseURL: origin, viewport: { width: 390, height: 844 }, trace: "retain-on-failure" },
  webServer: dir === undefined ? undefined : [
    {
      command: "uv run --locked python -m browser_server",
      cwd: process.env.BROWSER_API_DIR ?? "../api",
      url: api + "/health",
      env: { BROWSER_INTEGRATION_DIR: dir, BROWSER_API_PORT: String(apiPort), PYTHONPATH: "tests" },
    },
    {
      command: "node --import ./tests/browser/provider.mjs ./node_modules/next/dist/bin/next start -H 127.0.0.1 -p " + webPort,
      url: origin + "/auth/login",
      env: {
        BROWSER_INTEGRATION_DIR: dir,
        BROWSER_API_PORT: String(apiPort),
        AUTH_APP_ORIGIN: origin,
        APP_ENV: "development",
        AUTH_ENABLE_TEST_SIGNUPS: "true",
        NEXT_PUBLIC_SUPABASE_URL: "https://auth.classroom.invalid",
        NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: "sb_publishable_browser_test",
        BACKEND_API_URL: "https://api.classroom.invalid",
      },
    },
  ],
});