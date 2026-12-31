# PHASE 5G3 REPORT

## Current engineering checkpoint

Ready for draft PR preparation at the owner review checkpoint. Five remediation areas have local engineering evidence. The current complete suites passed 429 tests. This does not establish live model quality, hosted CI for this revision or operational acceptance. DV01–DV14 and the Phase 4 handback remain open. Production and real-pilot readiness remain NO-GO. No Phase 5H or 5I implementation.

| Local run | Result | Exit |
|---|---:|---:|
| Complete backend, SQLite and disposable PostgreSQL | 362 passed in 290.36 s | 0 |
| Standalone Chromium | 43 passed in 93.87 s harness time | 0 |
| Signed Chromium | 24 passed in 159.718 s harness time | 0 |
| Focused intake, tutor and citation runs | 23 passed in 22.97 s and 23 in 30.45 s | 0 each |
| Focused browser runs | 4 passed, then 2 after expanding mode and account coverage | 0 each |
| Explicit incorrect-premise fixture after the full run | 2 passed in 8.98 s | 0 |
| Baseline and candidate browser transfer probes | 1 passed each | 0 each |

Only the first three rows count toward 429. The last backend change made the learner's incorrect premise explicit in test data and asserted its presence. The runtime was unchanged. Prior 426-pass results and historical failures remain separate. The initial remediation lint found import and line-length issues, corrected before final checks. Final Ruff, 183-file formatting, offline uv lock and sync checks, production build, ESLint, TypeScript, npm ls, OpenAPI equality and regenerated TypeScript comparison all exited 0. The copied npm tree still reported two pre-existing extraneous packages, @emnapi/runtime and @img/sharp-wasm32. No installation or dependency edits. The security assertions in test_study_documents.py remain unchanged.

See the [mandatory acceptance report](17_MANDATORY_ACCEPTANCE_REMEDIATION_REPORT.md) for the final inventory and decision. The first implementation evidence below is retained for comparison.

<!-- g3-remediation-top -->
PR #44 baseline 3bec9c0. The private tutor now resolves the session guide on the server, binds it to durable turns and uses a bounded memory signal. Classroom grading and scheduling remain unchanged.

The first focused backend run passed 21 tests. Complete SQLite and disposable PostgreSQL regression then passed 360 with two failures (exit 1). The trusted instruction repeated the injection fixture marker, triggering an assertion before citation validation on both databases. Reworded the rule and omitted absent guide fields from serialized historical turns to preserve the withdrawal shape. Unchanged intake tests and expanded tutor subset passed 23. Complete repeat passed 362 in 291.33 s.

Initial signed tutor run passed one and failed one (exit 1). The new test selected a hidden theme field before opening Account menu. Corrected the test interaction without changing deadlines. Focused repeat passed one. Standalone Chromium passed 43. First complete signed run passed 20 with one failure (exit 1). Exam goal update returned 200 but the plan request was aborted (net::ERR_ABORTED) and scheduled minutes never appeared before the assertion deadline. Underlying cause unconfirmed. No exam code or assertions changed. Exam subset repeat passed both goals and mock exams. Complete signed repeat passed 21 in 153.776 s. A separate local signed cancellation probe held the status GET after acceptance, activated Stop waiting by keyboard and reopened the conversation. One POST and the original guide attribution were observed (1 passed). Successful runs exited 0. The three completed regression suites total 426 passes. Focused checks overlap or are separate probes.

No live or independently reviewed educational-quality claim. Complete performance and accessibility acceptance remain open. Preserve Phase 4 handback, DV01–DV14 and earlier 5I work. Production and real pilots remain NO-GO. Stop before subsequent milestones.

## Engineering evidence

- [01 EXISTING CHARACTER RUNTIME BASELINE](01_EXISTING_CHARACTER_RUNTIME_BASELINE.md)
- [02 GROUNDED CHARACTER TUTOR ARCHITECTURE](02_GROUNDED_CHARACTER_TUTOR_ARCHITECTURE.md)
- [03 PERSONALITY AND TEACHING STYLE INTEGRATION](03_PERSONALITY_AND_TEACHING_STYLE_INTEGRATION.md)
- [04 DOCUMENT RETRIEVAL AND CITATION GROUNDING](04_DOCUMENT_RETRIEVAL_AND_CITATION_GROUNDING.md)
- [05 CANONICAL EDUCATIONAL AGENT INTEGRATION](05_CANONICAL_EDUCATIONAL_AGENT_INTEGRATION.md)
- [06 LEARNER MEMORY AND ADAPTIVE TEACHING](06_LEARNER_MEMORY_AND_ADAPTIVE_TEACHING.md)
- [07 CHARACTER SESSION AND SWITCHING CONTINUITY](07_CHARACTER_SESSION_AND_SWITCHING_CONTINUITY.md)
- [08 MULTI COLLECTION AUTHORIZATION AND COMPATIBILITY](08_MULTI_COLLECTION_AUTHORIZATION_AND_COMPATIBILITY.md)
- [09 PROMPT SECURITY AND LEARNER ISOLATION](09_PROMPT_SECURITY_AND_LEARNER_ISOLATION.md)
- [10 CHARACTER TUTOR FRONTEND EXPERIENCE](10_CHARACTER_TUTOR_FRONTEND_EXPERIENCE.md)
- [11 EDUCATIONAL QUALITY EVALUATION](11_EDUCATIONAL_QUALITY_EVALUATION.md)
- [12 ACCESSIBILITY AND RESPONSIVE VERIFICATION](12_ACCESSIBILITY_AND_RESPONSIVE_VERIFICATION.md)
- [13 PERFORMANCE AND RESOURCE VERIFICATION](13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md)
- [14 FUNCTIONAL REGRESSION AND COMPATIBILITY REPORT](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md)
- [15 SKILL USAGE AND DEPENDENCY REVIEW](15_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md)
- [16 PHASE 5H IMPLEMENTATION HANDOVER](16_PHASE_5H_IMPLEMENTATION_HANDOVER.md)
- [SCREENSHOT MANIFEST](SCREENSHOT_MANIFEST.md)

Changes cover characters/teaching.py, tutor.py, tutor_contracts.py, storage/tutor_jobs.py, test_tutor_jobs.py, openapi.json, tutor-workspace.tsx, api.generated.ts, tutor.spec.ts, these 18 documents and both Phase 5 tracking files.

Suggested commit after approval — feat: bind private tutor turns to authorized teaching styles and grounded sources
