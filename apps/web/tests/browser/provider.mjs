// Test-only transport. Uses generated signing material; no external requests.
import { generateKeyPairSync, randomUUID, sign } from "node:crypto";
import { writeFileSync } from "node:fs";
import { join } from "node:path";

const { privateKey, publicKey } = generateKeyPairSync("ec", { namedCurve: "P-256" });
const kid = "browser-test-key";
const jwks = { keys: [{ ...publicKey.export({ format: "jwk" }), alg: "ES256", use: "sig", kid }] };
const integrationDir = process.env.BROWSER_INTEGRATION_DIR;
const integrationPort = Number(process.env.BROWSER_API_PORT);
if (integrationDir) {
  if (!Number.isInteger(integrationPort) || integrationPort < 1024 || integrationPort > 65535) {
    throw new Error("Invalid loopback integration port");
  }
  writeFileSync(join(integrationDir, "jwks.json"), JSON.stringify(jwks));
}
const issuer = "https://auth.classroom.invalid/auth/v1";
const subject = "96c289d7-76ef-4e17-aa2a-81260ec864eb";
const email = "learner@example.test";
const encode = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
const user = { id: subject, email, aud: "authenticated", role: "authenticated", app_metadata: {}, user_metadata: {} };
const original = globalThis.fetch;
// Browser workers share one fixture server, so mutable state belongs to each created lesson.
const lessons = new Map();
const choices = ["A", "B", "C", "D"];
const prompts = ["Which unit measures current?", "Which unit measures voltage?", "Which unit measures resistance?"];
const questions = prompts.map((prompt, index) => ({
  question_id: "a6c289d7-76ef-4e17-aa2a-81260ec864e" + index,
  prompt,
  options: choices.map((choice, i) => ({ choice, label: ["Ampere", "Volt", "Ohm", "Watt"][i] })),
  answer_key: "forbidden-fixture-key",
}));
const content = {
  explanation: "Ohm's law relates voltage, current and resistance.\n\n<script>unsafe_fixture()</script>",
  doubts: [{ question: "What changes if we double the resistance?", reply: "At fixed voltage, the current halves." }],
  personalized: false, includes_targeted_retest: true, questions,
};

function session(expired = false, loginEmail, recovery = false, age = 0) {
  const isolated = integrationDir && /^integration\+([0-9a-f-]{36})@example\.test$/.exec(loginEmail ?? "");
  const identity = isolated ? { ...user, id: isolated[1], email: loginEmail } : user;
  const iat = Math.floor(Date.now() / 1000);
  const exp = iat + (expired ? -10 : 3600);
  const payload = encode({ session_id: crypto.randomUUID(),
    ...(loginEmail === "logout-failure@example.test" ? { simulatedLogoutFailure: true } : {}),
    amr: [{ method: recovery ? "recovery" : "password", timestamp: iat - age }], sub: identity.id, ...(integrationDir ? {} : { email: identity.email }), aud: "authenticated", role: "authenticated", iss: issuer, iat, exp });
  const head = encode({ alg: "ES256", typ: "JWT", kid });
  const body = head + "." + payload;
  const signature = sign("sha256", Buffer.from(body), { key: privateKey, dsaEncoding: "ieee-p1363" });
  return { user: identity, access_token: body + "." + signature.toString("base64url"), refresh_token: expired ? "synthetic-expired-refresh" : "synthetic-refresh",
    token_type: "bearer", expires_in: expired ? -10 : 3600, expires_at: exp };
}

globalThis.fetch = async (input, init) => {
  const url = new URL(typeof input === "string" || input instanceof URL ? input : input.url);
  if (url.origin === "https://api.classroom.invalid") {
    if (integrationDir) return original("http://127.0.0.1:" + integrationPort + url.pathname + url.search, init);
    if (url.pathname === "/api/v1/health") {
      return Response.json({ status: "ok", service: "classroom-api" });
    }
    if (url.pathname === "/v1/me" && new Headers(init?.headers ?? input?.headers).get("authorization")?.startsWith("Bearer ")) {
      return Response.json({ learner_id: subject, status: "active" });
    }
    if (new Headers(init?.headers ?? input?.headers).get("authorization")?.startsWith("Bearer ")) {
      if (url.pathname === "/v1/me/preferences" && init?.method === "GET") {
        return Response.json({ revision:null, unavailable:false, settings:{
          version:1, guide:null, narration:true, text_only:false, speed:1, volume:10, voice:null, language:"en",
        } });
      }
      if (url.pathname === "/v1/topics") return Response.json([
        { id: "ohms-law", label: "Ohm's law", description: "Explore how voltage, current and resistance relate.", focus_concepts: ["current"], curriculum_version: "test" },
        { id: "electric-power", label: "Electric power", description: "Discover how a circuit transfers energy.", focus_concepts: ["power"], curriculum_version: "test" },
      ]);
      if (url.pathname === "/v1/lessons" && init?.method === "GET") {
        return Response.json({ items: [{ lesson_id: subject, topic_id: "ohms-law", created_at: "2026-11-30T11:00:00Z", status: "completed" }], next_cursor: null });
      }
      const [, lessonId, command] = url.pathname.match(/^\/v1\/lessons\/([^/]+)(?:\/(submission))?$/) ?? [];
      const lesson = lessons.get(lessonId);
      if (lesson && !command && init?.method === "GET") {
        if (lesson.receipt) {
          const completed = lesson.scoringReads++ > 0;
          const outcomes = lesson.receipt.answers.map(({ question_id, choice: selected_choice }, index) => ({
            question_id, selected_choice, correct_choice: choices[index],
            is_correct: selected_choice === choices[index],
            possible_misconception: selected_choice === choices[index] ? null : "You may have mixed up electrical units.",
            correction: selected_choice === choices[index] ? null : "Check the unit that belongs to the quantity in the question.",
          }));
          return Response.json({
            lesson_id: lessonId, topic_id: "ohms-law", status: completed ? "completed" : "scoring",
            submission_id: lessonId, content: completed ? content : undefined, poll_after_seconds: 1,
            score: completed ? {
              correct_count: outcomes.filter((item) => item.is_correct).length, total_count: 3,
              questions: outcomes, feedback_status: "available", observation_resolved: true,
            } : undefined,
          });
        }
        const status = lesson.reads++ === 0 ? "queued" : "awaiting_answers";
        return Response.json({ lesson_id: lessonId, topic_id: "ohms-law", status, gate_token: "fixture-gate",
          content: status === "awaiting_answers" ? content : undefined });
      }
      if (lesson && command === "submission" && init?.method === "POST") {
        const body = JSON.parse(new TextDecoder().decode(init.body));
        const key = new Headers(init.headers).get("idempotency-key");
        const { receipt } = lesson;
        if (receipt && (key !== receipt.key || JSON.stringify(body.answers) !== JSON.stringify(receipt.answers))) {
          return Response.json({ code: "conflict" }, { status: 409 });
        }
        if (body.gate_token !== "fixture-gate" || !key || body.answers.length !== 3 ||
            body.answers.some(({ question_id, choice }, index) => question_id !== questions[index].question_id || !choices.includes(choice))) {
          return Response.json({ code: "invalid_request" }, { status: 422 });
        }
        lesson.receipt ??= { answers: body.answers, key };
        return Response.json({ lesson_id: lessonId, submission_id: lessonId, status: "scoring", poll_after_seconds: 1 }, { status: 202 });
      }
      if (url.pathname === "/v1/lessons" && init?.method === "POST") {
        const id = randomUUID();
        lessons.set(id, { reads: 0, scoringReads: 0, receipt: null });
        return Response.json({ lesson_id: id, status: "queued", poll_after_seconds: 2 }, {
          status: 202, headers: { Location: "/v1/lessons/" + id, "Retry-After": "2" },
        });
      }
    }
    return Response.json({}, { status: 401 });
  }
  if (url.origin !== "https://auth.classroom.invalid") return original(input, init);
  if (url.pathname.endsWith("/jwks.json")) {
    return Response.json(jwks);
  }
  if (url.pathname.endsWith("/token")) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    const body = JSON.parse(typeof init?.body === "string" ? init.body : "{}");
    if (url.searchParams.get("grant_type") === "pkce" &&
        ["synthetic-email-code", "synthetic-old-code", "synthetic-wrong-intent"].includes(body.auth_code) && body.code_verifier) {
      return Response.json(session(false, undefined, body.auth_code !== "synthetic-wrong-intent",
        body.auth_code === "synthetic-old-code" ? 601 : 0));
    }
    if (url.searchParams.get("grant_type") === "refresh_token" && body.refresh_token === "synthetic-refresh") {
      return Response.json(session());
    }
    if (url.searchParams.get("grant_type") === "refresh_token" && body.refresh_token === "synthetic-expired-refresh") {
      return Response.json({ msg: "Synthetic session expired", error_code: "refresh_token_not_found" }, { status: 400 });
    }
    if (body.password === "synthetic-success" || body.password === "new-synthetic-password" || body.password === "synthetic-expired") {
      return Response.json(session(body.password === "synthetic-expired", body.email));
    }
    return Response.json({ msg: "Synthetic invalid credentials", error_code: "invalid_credentials" }, { status: 400 });
  }
  if (url.pathname.endsWith("/logout")) {
    const body = new Headers(init?.headers).get("authorization")?.split(".")[1];
    if (body && JSON.parse(Buffer.from(body, "base64url").toString()).simulatedLogoutFailure) {
      throw new TypeError("Synthetic logout offline");
    }
    return new Response(null, { status: 204 });
  }
  if (url.pathname.endsWith("/signup")) return Response.json(user);
  if (url.pathname.endsWith("/recover")) {
    const { email } = JSON.parse(typeof init?.body === "string" ? init.body : "{}");
    if (email === "missing@example.test" || email === "limited@example.test") {
      return Response.json({ msg: "Synthetic private mail detail" },
        { status: email === "missing@example.test" ? 400 : 429 });
    }
    return Response.json({});
  }
  if (url.pathname.endsWith("/user") && init?.method === "PUT") return Response.json(user);
  return Response.json({ msg: "Unexpected synthetic route" }, { status: 400 });
};
