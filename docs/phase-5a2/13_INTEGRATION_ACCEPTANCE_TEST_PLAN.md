# 13 · Acceptance test plan

Future verification only. Use disposable synthetic fixtures and isolated accounts, fixed clocks and versioned inputs. Retain original behavioral assertions and deadlines. No network provider calls in the offline evaluation.

| Group | Reproducible exercise | Pass condition |
|---|---|---|
| V1 evaluator | Hand-score empty, short, duplicated, overlapping and failed lists at 1, 3 and 6. Change one manifest field and omit a case | Exact counts, floating error ≤ 1e-9, all failures charged, invalid comparison blocked |
| V2 retrieval | Freeze the [corpus](05_SYNTHETIC_EDUCATIONAL_BENCHMARK_SPECIFICATION.md), repeat cold and warm runs, force timeout and stale index separately | Stable ordered IDs, full denominator, zero foreign or withdrawn disclosures. Challenger must meet 04 before promotion |
| V3 grounding | On SQLite and PostgreSQL use two sessions, pause at lookup, inference and publication in separate cases. Race deletion, re-extraction, epoch reset, lost lease and replay. Exercise all 06 selection cases | Exact original ranges or abstention. Zero stale publications, revived work or leaked excerpts. Independent notes survive |
| V4 characters | Try every default, alternate, forbidden pair and invalid registry. Switch while playing, submitting and recovering a turn. Inject stale audio and preference events | One audio owner, visible text, unchanged turn, receipt, score, context and evidence, no preference bleed |
| V5 learning evidence | Snapshot durable checkpoint, attempts, grades, retest decisions, memory epoch and FSRS schedule. Compare same deterministic inputs across profiles. Clear memory during read, change timezone over DST | No profile-dependent differences or lost receipts. Only authorized mutations change records. Tentative evidence stays labelled, scheduling instants unchanged by display |
| V6 signed UI | Desktop and mobile, keyboard and screen reader, 200% zoom, reduced motion, light/dark, slow and failed requests, account switch, refresh and back | Focus restored, accessible status, no clipped actions, private state cleared, no unexpected route cost or hydration error |

Run every [security probe](11_SECURITY_AND_LEARNER_ISOLATION_REQUIREMENTS.md) applicable to the slice, including direct API requests outside the UI. Validate generated contracts, migration compatibility, backend tests and lint, frontend type checks, lint, production build, standalone and signed integrated Chromium suites. Use one graph worker per database. Simulate competing stale claims with controlled independent sessions. Do not run parallel graph workers.

Record revision, dependency locks, synthetic fixture digest, OS, database, browser and device, command, exit, pass/fail/skip counts, redacted traces, actual screenshots, baseline comparison and rollback retest. Missing evidence stays open. Synthetic events do not prove physical device support. Require independent accessibility, educational and privacy review before corresponding sign-off. Preserve [Phase 5 acceptance criteria](../PHASE_5_ACCEPTANCE_CRITERIA.md).
