# 03 Performance Measurement Methodology

### Protocol

Local Windows host, pinned Next.js production build, Chromium 159.0.8154.6, signed synthetic API and one worker per disposable database. Fresh authenticated browser context per cold trial, scale 1, desktop 1440×900 or mobile 390×844 at 4× CPU slowdown. No network shaping. Alternate device order. A fresh context does not flush OS, DNS or server caches. No competing suite intentionally scheduled during timed collection.

The general matrix starts with one published adaptive lesson, one completed lesson, one ready two-page PDF, one deck and card, one goal and one submitted mock. Data are equivalent after reseeding, not identical account IDs. Cold target visibility plus 350 ms gives buffered LCP and navigation loadEventEnd. Return through dashboard after activity is ready. For lessons measure Reviewed topics first. The mobile drawer opens before activation. Warm elapsed uses captured click through Playwright visibility, including observation delay. General paths alternate programmatic link activation and keyboard. Catalog additionally requires its heading. The frame probe may detect shared dashboard content early. Treat that gap as diagnostic only.

Only the mock page implementation changed. Compare it in separate simultaneously available builds, with serial, alternating order and identical empty lesson history plus one submitted mock. Alternate pointer and keyboard. No comparison to historical empty study pages. The other routes use unchanged source. No second full-build speedup claim for those routes.

### Measurement interpretation

Raw JSONL holds UTC, free host bytes and cumulative per-host idle and total CPU milliseconds at both ends, browser performance entries for requests (relative start, first byte and end), non-input shifts, long tasks and event samples. RSC and browser-facing gateway timings include network and server processing. They do not isolate backend, middleware, React commit or hydration. A long task does not identify its owner. No sensitive request bodies or auth headers in the report. IDs in local logs must stay private.

Nearest rank, untrimmed successful observations. Report failures separately, never assign zero latency. Layout instability uses maximum session windows with 1 s gaps and a 5 s window cap over observed non-input shifts. The observation ends after target readiness and two frames. This cannot certify an entire learner session. Gzip sum of unique initial script bodies sampled once per profile is not a wire capture. Local event timing samples have a 16 ms reporting floor and are not standards-based page INP.

### Raw locations

Sibling work/i-final holds the baseline web copy, web/tests/integration/i.spec.ts, pair.spec.ts, diagnostics, signedMatrix.jsonl, signedResume.jsonl, signedBlock files, signedPair.jsonl and shots. work/i-check holds the candidate build, tests, logs and lifecycle evidence. Keep profiles, traces, databases and local auth material outside Git. Scripts are local verification aids. Histories remain in the original phase report folders.

The corrected study build and final signed checks are under sibling work/i-release. The paired study driver is work/i-final/web/tests/integration/compareStudy.spec.ts. Keep browser-generated traces and fixture directories private. The three measurement populations and failed stages are indexed in 04–06. Paired automation totals are driver exits. Counts in the tables are checks of individual JSONL rows.

## Bounded comparison protocol

Pair work/i-release (before desktop reservation) and work/i-bounded (after). Same API source, two disposable databases, one graph worker per database. Only globals.css differed under web/src. Use work/i-release/pairedBound.py and web/tests/integration/bounded.spec.ts in that scratch area. The two signed production builds were available together. Exercise one browser context at a time. Use the populated fixture, cold and dashboard procedure above. Alternate build and profile order by round and keep matching activation within pairs. Desktop cards plus mobile practice, results, study, goals and visuals only. Fresh equivalent fixtures for rounds 0–9 and 10–19. No discarded timings. Preserve signedBound1 and signedBound2 JSONL and logs outside Git. Both timing drivers passed (exit 0, 467.623 and 304.407 s). Counts and budgets are evaluated from rows separately. Pooled host CPU busy estimate p50/p75/p95/max 37.1/41.6/55.1/92.9% from CPU time deltas, initial free bytes ranged 2,356,666,368–3,731,623,936. No evidence isolating a host cause.
