# Production-mode timing and resources

Local Windows synthetic Chromium. Five sequential login → account → reload → authenticated topics → logout cycles per build. Same local fixture, fresh page navigation, no network shaping. Sign-in includes a synthetic provider delay. Use nearest rank p75 (fourth sorted observation). Not an interleaved study or approved Phase 5 matrix. Milliseconds.

| Metric | Baseline series | Candidate series | p75 before → after |
|---|---|---|---|
| Sign-in click through active account | 940,892,889,872,899 | 905,892,900,909,867 | 899 → 905 |
| Account reload through active | 182,149,120,111,152 | 134,98,96,100,123 | 152 → 123 |
| Authenticated topics round trip | 53,39,37,47,25 | 55,33,23,20,45 | 47 → 45 |

Authenticated request timing includes gateway and synthetic backend, not isolated JWT verification. A synthetic single forced refresh took 351 ms and the pair 338 ms wall clock on separate runs. The fixture waits 300 ms for token responses. Both concurrent requests returned 200 and cookie updates. No production latency or coalescing claim.

First-cycle browser-observed classroom API calls during sign-in were one on each build. First journey script gzip 157,110 → 157,386 bytes (+276 B, below 15 KiB for this sample). Summed non-input layout shifts observed through sign-in were zero throughout. After forced GC, candidate logout heap bytes 4,237,892 / 4,227,840 / 4,229,800 / 4,227,420 / 4,255,952, first to last +18,060. Baseline +15,968. One document, 64–65 nodes, 322–323 JS listeners and no auth-token cookies after each candidate logout. Session selector remains signed out. Counts cannot establish full collection.

Retain the [original budgets and misses](../phase-5i/13_FINAL_PERFORMANCE_ACCEPTANCE_MATRIX.md), including practice return 526.8 ms vs 500 and mobile goals load 1,101.5 ms vs 1,000, draft insertion shifts, full INP and long-session memory. Do not equate a sign-in transaction with a warm in-app navigation. No performance acceptance.
