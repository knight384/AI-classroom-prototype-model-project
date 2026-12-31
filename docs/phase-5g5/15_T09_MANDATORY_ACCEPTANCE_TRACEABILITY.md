# 15 T09 Mandatory Acceptance Traceability

This [T09 plan](../PHASE_5_CHARACTER_TUTOR_TEST_PLAN.md) review separates local implementation from real asset clearance. Source roots apps/web/src/lib and apps/web/src/components/workspace. See [counts](14_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md) and [baseline](01_CHARACTER_RENDERING_BASELINE.md).

| Brief | Original requirement | Implementation and evidence | Limit and disposition |
|---|---|---|---|
| 1–3 | Branch, merged checks, boundaries | Git and Foundation verified, guide context reused | Verified baseline. Local changes not hosted |
| 4–5 | Distinct original adult portraits with provenance | [Seven designs](03_SEVEN_CHARACTER_VISUAL_DESIGN_SPECIFICATIONS.md) and one generated board | Proposed only. Distribution blocked by rights and owner review |
| 6–7 | Collection-aware release, unknown or denied resources | portrait-policy.ts and portrait-admission.ts. Catalog scale and synthetic tests reject unknown member, bad fallback, status, tampering, unsupported type and expiry | Verified fixtures. No external releases |
| 8–9 | Static images, state integrity and fallback | portrait.tsx, guide-line, dictation, tutor and board. Browser tests decoded WebP, event checks distinguish listening, pending, review and feedback | Synthetic raster only. PNG allowed by grammar but no approved PNG tested. No speech sync |
| 10 | Interrupted transition, switching, disposal and focus | portraits.spec.ts delayed a candidate and replaced it, simulated 404 and missing decode. DOM cleared and focus retained. Four successive application switches and keyed navigation tested | Local T09 verified. No physical GPU claim |
| 11 | Integrate all eligible surfaces without assessment changes | GuidePicker, GuideLine, shell, controls and mock-exams. Signed tests covered speakers, retrieval, exams, answers and receipts | Real UI fallback verified. Populated classroom measured. Final art on every route outstanding |
| 12 | Reduced motion, text, focus and optional media | Computed none under reduction, no new media on text-only picker reopen. Keyboard and enlarged-text checks passed | Local sample only. Full AT and devices open |
| 13 | Revocation and capability loss | Offline fixture invoked withdrawPortraits, zero attached stills, preserved guide name. Browser adapter with missing decode and unknown image kept controls. Account switch removed images | Local deny hook verified. No remote push channel or recall guarantee |
| 14 | No new inference or authority | No educational imports in adapter. One lesson creation and no switch-generated submissions in measured flow. Signed account and source tests passed | Local synthetic providers only |
| 15–19 | Compatible tools, regressions, measurements and captures | [Tools](16_SKILL_USAGE_AND_DEPENDENCY_REVIEW.md), [samples](13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md), [register](SCREENSHOT_MANIFEST.md) | Conditional. No final art, full benchmark or independent review |
| 20–23 | Document decision and stop | [Handover](17_PHASE_5G6_IMPLEMENTATION_HANDOVER.md), tracking and inventory | No 5G.6 or release approval |

No original asset has passed admission. Before any populated release verify final approved raster variants, offline behavior after reload, trusted withdrawal delivery, per-surface fallback, rights/credit placement and all unresolved budgets. No inference capability or authority is added by this architecture.

## Finalization evidence

Signed review-v2 mapped all 49 guide/state combinations to two approved-direction candidates per guide. A test held the actual explaining decode promise after native decode, withdrew the pack, then released the promise. Focus stayed unchanged, no late portrait appeared, Tavi attribution persisted and Board remained enabled. Missing files, reduced motion, text-only, offline withdrawal and account change passed. Actual release resolver denied the review version. [Samples](13_PERFORMANCE_AND_RESOURCE_VERIFICATION.md) do not certify device or ongoing performance. Final T09 acceptance remains conditional.

## Conditional closeout · review-v3

Owner conditionally accepted architecture. Corrected pack signedQC passed 4/4 across surfaces, all 49 mappings, missing images, offline revocation, interrupted decode, focus, reduced motion, text-only mode, disposal and account change. No grade-specific negative expression. Earlier graphics-loss check retained. Production resolver and build admission rejected the review pack even with matching pin. Hold final T09 for authorized packaging, withdrawal delivery, device, manual accessibility and sustained performance checks.
