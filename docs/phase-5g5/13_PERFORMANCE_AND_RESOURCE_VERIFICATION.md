# 13 Performance And Resource Verification

One matched local production observation per configuration. Signed Chromium 390×844, network emulation 60 ms latency, 200000 B/s down and 100000 B/s up. New learner, classroom route, picker by keyboard, apply Nera, create lesson, inspect ready lesson. Local gzip of unique script responses through network idle. Image bytes are Resource Timing encoded bodies, excluding headers. Asset and JS bytes kept separate.

| Configuration | Catalog JS B | Through lesson JS B | Portrait B through lesson | Picker ms | Layout shift sum | Idle task ms / 1 s |
|---|---:|---:|---:|---:|---:|---:|
| Merged baseline |154763|164728|0|233|0.01515|4|
| Candidate, empty manifest |150569|160609|0|309|0.01515|4|
| Synthetic pack |154979|165019|912|268|0.01093|3|

Versus baseline, delivered candidate −4194/−4119 B and synthetic +216/+291 B, within the sampled 15 KiB budget. Bundle composition can change across builds. No portraits requested before opening picker. No extra POST during initial selection. Synthetic switch measurement includes waiting for preview and active decode. In-session text-only mode removed frames and reopening the dialog added zero media requests. Initial shift sum zero across all three, table shows cumulative non-input sample. No speedup or navigation percentile conclusion.

Fixture only: 49 local geometric WebPs at 96×96 and 228–230 B each, below 60 KiB but far smaller than final art. Five decode waits including fetch measured 10, 91, 88, 82 and 95 ms. Board switch sample covered seven frame intervals at 16.6–16.7 ms, no observed long task. Too short to certify transition p95. Idle observer saw zero image insertions/removals across configurations. TaskDuration indicates browser main-thread work, not system CPU. Reduced-motion computed animation was none.

Three catalog → lesson → catalog cycles after forced GC each retained one visible still. Total JS used heap 5099300 → 5397232 → 5598272 B (+498972). Does not isolate renderer cost or rule out leaks. Recheck actual exports, decoded/GPU memory, transition and retained heap budgets over long sessions at 5I. Preserve [earlier performance backlog](../phase-5h/18_PHASE_5I_IMPLEMENTATION_HANDOVER.md).

## Owner direction and review-v2

Same single mobile procedure, isolated local-review build. Initial 151899 B gzip scripts, 0 portrait requests and zero shift. Through lesson 161939 B gzip scripts, 48564 B encoded portrait bodies (includes repeated requests), cumulative non-input layout shift 0.01093. Picker through apply 528 ms including automation. Four decode promises including network took 178, 92, 172 and 173 ms. Fourteen frame intervals 16.5 to 16.8 ms with no observed long task. Reduced motion computed none. Idle TaskDuration 5 ms in one second, zero still mutations. Three return trips after forced GC retained one still and 5017124, 5312032, 5538536 B total JS used (+521412 B). No GPU measurement. Single observations cannot certify p75, long-session stability or causality. The local-review hook and metadata differ from release. Individual bodies 13764 to 21708 B, below 60 KiB each. See signedArt.log in ../work/g5-art.

## Finalization evidence

In signedInterrupt.log Chromium decoded 14 individually fetched local blob URLs after transfer in 2.7 to 5.6 ms each (median 4.35 ms). Includes scheduling, excludes fetch and does not isolate raw codec CPU. URLs revoked after each decode.

## Conditional closeout · review-v3

Corrected review-v3, same constrained 390 by 844 procedure. Initial 151920 B gzip scripts, no media and zero shift. Through lesson 161960 B scripts, 48492 B portrait bodies, shift sum 0.003708. Picker through Apply 638 ms in one automated sample, not a navigation percentile. Decode promises including fetch 178/6/161/166 ms. Local blob decode across 14 files 7.9–26.7 ms, median 9.55 ms. Twenty frame intervals 16.5–16.8 ms, no observed long task. One idle second 11 ms task duration and zero image mutations. Three post-GC observations one still each, JS heap 5061432, 5344016, 5556388 B (+494956). Retain earlier evidence. No physical, GPU, long-session or full performance acceptance.
