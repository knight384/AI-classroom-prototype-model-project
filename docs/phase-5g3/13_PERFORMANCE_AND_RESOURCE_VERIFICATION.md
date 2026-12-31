# 13 PERFORMANCE AND RESOURCE VERIFICATION

One signed synthetic mobile Chromium probe per production build, exit 0 on both. Fresh 390×844 pages loaded the same empty classroom and tutor, waited for the start control or empty conversation state and counted unique script response bodies individually gzip-compressed. Then keyboard activation of the guide trigger was timed until the Tavi radio became visible, including Playwright overhead.

| Route | Local 5F gzip bytes | 5G.3 bytes | Growth | Guide open before → after |
|---|---:|---:|---:|---|
| Classroom | 154167 | 154217 | 50 | 64 → 64 ms |
| Tutor | 157468 | 157911 | 443 | 49 → 52 ms |

Baseline is the previous local production build with its matching frontend, using the same current synthetic backend. No learner content or credentials were retained in metrics. These small samples fit the 15 KiB growth allowance. They cannot demonstrate percentile compliance. Pending tutor UI was observed at 367 ms in the initial focused run and 93 ms in the corrected run with the POST held. This includes automation time and excludes provider generation. The first run later failed on theme selection. No inference latency claim.

The switch test observes a single initial POST even when switching during dispatch. Guide resolution uses local registry metadata. A guided provider turn adds one indexed read of at most twenty concept IDs, without another retrieval or inference. Existing no-match path skips the provider. Each accepted turn can still retry under existing job policy.

No claims of full performance acceptance. Carry 5D mobile results and desktop practice variability, 5E study navigation, retrieval and revoked previews, and 5F mobile load tails to 5I. Retain navigation ≤500 ms, load ≤1,000 ms, LCP ≤2,500 ms, CLS ≤0.10, gzip growth ≤15 KiB per route and the remaining interaction, memory and physical-device checks.

<!-- g3-remediation -->
## Mandatory remediation

Two single-run production probes used fresh signed 390×844 Chromium pages on loopback, the prior 5G.3 build and the remediated build against the same synthetic backend. Unique initial scripts were gzip-compressed individually. Tutor transfer changed from 157,911 to 159,006 bytes (+1,095). Classroom changed from 154,217 to 154,415 (+198). Both are below the 15 KiB growth allowance. Keyboard guide opening to visible choices measured 95 to 75 ms for the tutor and 101 to 72 ms for classroom. These are single observations including Playwright, not percentile estimates.

Six mode changes took 113 ms in the complete run (200 and 134 ms in focused runs). The pending indicator appeared after 27 ms. Changing modes did not increase the counted tutor POSTs. Destination tabs use their existing authorized reads. Planning checks document metadata only when opened with a reference. No source text is embedded in a URL. Learners must still explicitly request generation and accept drafts.

After observing the successful deletion response, the complete signed test observed the source notice, preview removal and synthetic audio cancellation within 40 ms for active speech and 35 ms for queued speech. Earlier focused observations were 63 and 39 ms. Timing starts after the DELETE response is observed and includes test automation. It excludes network transit and may miss earlier notification delivery. No late callback restored playback. The current tab receives a local event. Other same-origin tabs can receive a BroadcastChannel invalidation. Returning to a visible tutor checks the ready list. A remote device or silent background deletion has no instantaneous delivery guarantee. Physical speech hardware was not tested.

Preserve earlier 5D, 5E and 5F navigation, retrieval, revoked preview and tail latency follow-ups for 5I, including full INP, CLS, physical devices and retained memory. No thresholds changed.
