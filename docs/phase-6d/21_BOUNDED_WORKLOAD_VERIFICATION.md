# 21 Bounded Workload Verification

## Fixed local protocol before measurement

One baseline archive at 163f015 and one opt-in candidate. Each uses a separate disposable SQLite database, synthetic ES256, in-process ASGI and local key fixture. Stop on status or identity mismatch, error or 120 seconds per measured workload. No external traffic, cost or generation. One session bootstrap, 24 interleaved rounds of deck read, document poll and exam timing, eight surplus polls, four concurrent learners over four rounds, eight small document admissions and eight replays. Candidate only, advance synthetic time one minute and verify recovery. The request budget for this experiment is 24 per owner and lane, 128 aggregate and eight concurrent in a 60 second window. For cleanup cost run 21 rounds of 24 local entries then one expiring sweep. These are synthetic boundaries, not deployment rates.

Separate two-process queue check uses one slot, two simultaneous uploads, a peer, replay and withdrawal. Separate browser drill uses a four-second single-upload window and isolated synthetic accounts. No assertion deadlines extended.

## Observations

Both benchmark processes exited 0. Candidate accepted all 72 ordinary interleaved requests and all 16 peer calls, rejected eight of eight intended surplus polls and accepted the first post-expiry request. Eight admissions and eight identical replays produced eight documents. No unexpected denial among these 105 expected successes including recovery, excluding bootstrap. Baseline also accepted all eight excess polls. One active queue slot admitted exactly one of two competing same-owner processes. The signed checks separately exercised essential work under pressure.

Small samples and unrelated host activity limit attribution. Cooldowns were tested with controlled time at the API and real time in the browser. No tenant, provider work, external traffic or stress generation.
