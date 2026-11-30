import type { components } from "@/types/api.generated";

type Health = components["schemas"]["Health"];
export type BackendStatus = "connected" | "unavailable" | "unconfigured";

export async function getBackendStatus(): Promise<BackendStatus> {
  const baseUrl = process.env.BACKEND_API_URL;
  if (!baseUrl) return "unconfigured";

  try {
    const url = new URL("/api/v1/health", baseUrl);
    if (!["http:", "https:"].includes(url.protocol) || url.username || url.password) {
      return "unconfigured";
    }

    const response = await fetch(url, {
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(2500),
    });
    if (!response.ok) return "unavailable";

    const body: unknown = await response.json();
    const health: Required<Health> = { status: "ok", service: "classroom-api" };
    return body &&
      typeof body === "object" &&
      "status" in body &&
      "service" in body &&
      body.status === health.status &&
      body.service === health.service
      ? "connected"
      : "unavailable";
  } catch {
    return "unavailable";
  }
}
