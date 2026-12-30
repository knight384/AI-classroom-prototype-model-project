# 03 Learning Continuity And Resume Implementation

StudyHome preserves server order, keeps the first occurrence of each lesson identifier, promotes the first awaiting_answers item and excludes it from the remaining list. Dates use UTC. The five-item scope includes the promoted item. A completed lesson opens View lesson. Queued, generating and scoring open their existing status view. Failed and expired entries direct learners to check recovery on the authorized reader. This grants no automatic retry or restart.

Continue learning and Resume practice use native links with encoded IDs. Start invokes the existing creation command with a synchronous pending guard and per-topic idempotency key retained across uncertain retries in that mount. A late completion after unmount cannot redirect the new view. Browser evidence and the signed worker round trip are indexed in [regression](11_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md).
