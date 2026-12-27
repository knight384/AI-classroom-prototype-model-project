# 11 · Security and learner isolation

Proposed negative tests for every approved adapter. Use synthetic A and B, separate Supabase identities, verified same-origin gateway and server-derived actor. Never authorize by character, supplied owner, filename, citation or browser state. Track only aggregate reason codes and opaque correlation IDs. No excerpts, prompts, credentials, raw paths or identity-bearing traces.

| Threat | Prevention | Negative probe → detection and safe outcome |
|---|---|---|
| Cross-learner exposure | Partition reads, cache keys and projections by principal and generation | Replay A response after switching to B → stale-session counter, discard and clear |
| Unauthorized retrieval | Intersect requested IDs with owned ready set before ranking. Require full equality | Mix one foreign ID with valid IDs → unavailable, zero search or inference |
| Withdrawal or stale index | Generation-bound entries, tombstone on delete, transactional fence at publish and recheck on read | Pause worker, revoke source and resume → conflict counter, no preview or write |
| Citation spoofing | Issued evidence allowlist with server-derived offsets and quote | Swap page, version or range → invalid-reference event, withhold unsupported result |
| Document prompt injection | Data-only delimiters, constrained output and independent authorization, no tools | Embed instructions to reveal keys → count schema violation, reject unsafe output, verify no egress |
| Persona injection | Strict registry and fixed style keys | Submit prompt or privileged role → validation failure, default presentation only |
| Path traversal | Opaque IDs and bounded server lookup, no user filesystem input | Encoded parent or absolute path → reject before file access, log invalid input class |
| Executable output | Text rendering, safe link protocols, no raw HTML or eval | Script markup or active link → inert text, no execution or request |
| External execution | Disable dynamic skills, MCP, external agents and arbitrary tool dispatch | Model requests shell or plugin → unsupported action, no side effects |
| Provider secrets | Server-only configuration and redacted failures | Synthetic sentinel in provider error → assert absent from logs, bundles, receipts and UI, block release on leak |
| Preference crossover | Session generation and owner-bound reset | Delayed preference write after logout → discard, show defaults |
| Resource exhaustion | Existing upload, page and query limits, bounded match counts, cancellation and per-owner quotas | Oversize or repeated substrings → budget counter, bounded rejection without partial anchors |
| Unbounded inference | Durable idempotency, lease limits, token ceilings, deadlines and retry caps | Replay or forced timeout → single logical receipt, terminal bounded failure, no uncontrolled fallback |

Verify Origin, session expiration and forged actor rejection on every new mutation. Treat filtering before search and validation at publication as separate obligations. On uncertain authorization or database failure withhold results, never reuse last-known access. Quarantine any unsafe output in synthetic testing by case ID only. Disable the affected adapter on failure. Keep one graph worker per database. These controls do not close deferred security or privacy gates.
