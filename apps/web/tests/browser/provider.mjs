// Test-only transport. Uses generated signing material; no external requests.
import { generateKeyPairSync, sign } from "node:crypto";

const { privateKey, publicKey } = generateKeyPairSync("ec", { namedCurve: "P-256" });
const kid = "browser-test-key";
const issuer = "https://auth.classroom.invalid/auth/v1";
const subject = "96c289d7-76ef-4e17-aa2a-81260ec864eb";
const email = "learner@example.test";
const encode = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
const user = { id: subject, email, aud: "authenticated", role: "authenticated", app_metadata: {}, user_metadata: {} };
const original = globalThis.fetch;
let expireOnRefresh = false;
let lessonReads = 0;

function session(expired = false) {
  const iat = Math.floor(Date.now() / 1000);
  const exp = iat + (expired ? -10 : 3600);
  const payload = encode({ sub: subject, aud: "authenticated", role: "authenticated", iss: issuer, iat, exp });
  const head = encode({ alg: "ES256", typ: "JWT", kid });
  const body = head + "." + payload;
  const signature = sign("sha256", Buffer.from(body), { key: privateKey, dsaEncoding: "ieee-p1363" });
  return { user, access_token: body + "." + signature.toString("base64url"), refresh_token: "synthetic-refresh",
    token_type: "bearer", expires_in: expired ? -10 : 3600, expires_at: exp };
}

globalThis.fetch = async (input, init) => {
  const url = new URL(typeof input === "string" || input instanceof URL ? input : input.url);
  if (url.origin === "https://api.classroom.invalid") {
    if (url.pathname === "/api/v1/health") {
      return Response.json({ status: "ok", service: "classroom-api" });
    }
    if (url.pathname === "/v1/me" && new Headers(init?.headers ?? input?.headers).get("authorization")?.startsWith("Bearer ")) {
      return Response.json({ learner_id: subject, status: "active" });
    }
    if (new Headers(init?.headers ?? input?.headers).get("authorization")?.startsWith("Bearer ")) {
      if (url.pathname === "/v1/topics") return Response.json([
        { id: "ohms-law", label: "Ohm's law", description: "Explore how voltage, current and resistance relate.", focus_concepts: ["current"], curriculum_version: "test" },
        { id: "electric-power", label: "Electric power", description: "Discover how a circuit transfers energy.", focus_concepts: ["power"], curriculum_version: "test" },
      ]);
      if (url.pathname === "/v1/lessons" && init?.method === "GET") {
        return Response.json({ items: [{ lesson_id: subject, topic_id: "ohms-law", created_at: "2026-11-30T11:00:00Z", status: "completed" }], next_cursor: null });
      }
      if (url.pathname === "/v1/lessons/" + subject) {
        const status = lessonReads++ === 0 ? "queued" : "awaiting_answers";
        return Response.json({ lesson_id: subject, topic_id: "ohms-law", status,
          content: status === "awaiting_answers" ? {
            explanation: "Ohm's law relates voltage, current and resistance. For a fixed resistance, doubling voltage doubles current.\n\n<script>unsafe_fixture()</script>",
            doubts: [{ question: "What changes if we double the resistance?", reply: "At fixed voltage, the current halves." }],
            personalized: false, includes_targeted_retest: false,
            questions: [{ question_id: subject, prompt: "Which unit measures current?", options: [{ choice: "A", label: "Ampere" }, { choice: "B", label: "Volt" }], answer_key: "forbidden-fixture-key" }],
          } : undefined,
        });
      }
      if (url.pathname === "/v1/lessons" && init?.method === "POST") {
        lessonReads = 0;
        return Response.json({ lesson_id: subject, status: "queued", poll_after_seconds: 2 }, {
          status: 202, headers: { Location: "/v1/lessons/" + subject, "Retry-After": "2" },
        });
      }
    }
    return Response.json({}, { status: 401 });
  }
  if (url.origin !== "https://auth.classroom.invalid") return original(input, init);
  if (url.pathname.endsWith("/jwks.json")) {
    return Response.json({ keys: [{ ...publicKey.export({ format: "jwk" }), alg: "ES256", use: "sig", kid }] });
  }
  if (url.pathname.endsWith("/token")) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    const body = JSON.parse(typeof init?.body === "string" ? init.body : "{}");
    if (url.searchParams.get("grant_type") === "pkce" &&
        body.auth_code === "synthetic-email-code" && body.code_verifier) {
      return Response.json(session());
    }
    if (url.searchParams.get("grant_type") === "refresh_token" && expireOnRefresh) {
      return Response.json({ msg: "Synthetic session expired", error_code: "refresh_token_not_found" }, { status: 400 });
    }
    if (body.password === "synthetic-success" || body.password === "synthetic-expired") {
      expireOnRefresh = body.password === "synthetic-expired";
      return Response.json(session(expireOnRefresh));
    }
    return Response.json({ msg: "Synthetic invalid credentials", error_code: "invalid_credentials" }, { status: 400 });
  }
  if (url.pathname.endsWith("/logout")) return new Response(null, { status: 204 });
  if (url.pathname.endsWith("/signup")) return Response.json(user);
  if (url.pathname.endsWith("/recover")) return Response.json({});
  if (url.pathname.endsWith("/user") && init?.method === "PUT") return Response.json(user);
  return Response.json({ msg: "Unexpected synthetic route" }, { status: 400 });
};
