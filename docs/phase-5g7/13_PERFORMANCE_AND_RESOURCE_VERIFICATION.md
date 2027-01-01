# Preference performance and retained resources

One bounded diagnostic per configuration. Use a local production Next build, signed synthetic account, Chromium 390 × 844 with 60 ms CDP latency and 200000/100000 B/s download/upload. Open classroom, wait for the Ohm’s law button, choose Nera, create the lesson, exercise simulated narration with Nera, Tavi and Nera, save, reload the lesson and observe through network idle. Sum gzip sizes of distinct script responses and buffered non-input layout shifts. Retain work/g7 probe.txt, probe-detail.txt and logs outside Git.

| Diagnostic | Catalog gzip B | Through lesson B | Reload shift sum |
|---|---:|---:|---:|
| [5G.6 empty](../phase-5g6/13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) |154407|163627|No saved restoration|
| signedEmpty7 |156523|165743|0.12781|
| signedDetail |156523|165743|0.26722|
| signedStable |156551|165771|0.02099|

The first sample stopped at visible restoration. The following two observed through network idle. All three scripts exited 0. The first two exceeded the 0.10 layout threshold. The detailed trace shows the guide control widening from 135 to 161 px. Account summary moved to row two, header grew 72 to 121 px and main moved 49 px. Keep the guide prefix available to assistive technology but visually compact on small screens and reserve label width. Final header stayed at 72 px. Remaining observed shifts included lesson content. Final sample growth +2144 B at both checkpoints, within the 15 KiB allowance for these samples. No portrait bytes.

Final observed catalog readiness 363.9 ms, picker through Apply 132 ms. One initial GET 82.4 ms, one explicit POST 97.9 ms and one reload GET 79.9 ms ending at 211 ms from navigation. No extra educational command on save. Independent profile navigation across five workspace links made zero preference calls. In signedFinal a clean tab saw initial GET 13.8 ms, save 22.1 ms and one notification-triggered GET 17 ms. The mobile dashboard reload request took 36.3 ms. These are Resource Timing samples, not service guarantees.

After forced GC the three speech cycles and switches increased JS heap from 5,468,748 to 5,698,256 B (+229,508 B). Zero active simulated utterances after stop. This includes other lesson work. No physical timing, native-memory, leakage, p75 or full-route acceptance. Preserve prior 5D, 5E, 5F, 5G.5 and 5G.6 findings for 5I, including 500 ms navigation, 2500 ms LCP, 750 ms ready-page retrieval, INP, CLS, transfer and sustained memory checks.
