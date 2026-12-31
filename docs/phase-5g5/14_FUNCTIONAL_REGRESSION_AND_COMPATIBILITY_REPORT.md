# 14 Functional Regression And Compatibility Report

The [5G.4 runs](../phase-5g4/13_FUNCTIONAL_REGRESSION_AND_COMPATIBILITY_REPORT.md), 431 previous passes, earlier 5H failures and all failed local logs remain historical evidence. No new hosted workflow claimed. Local Windows production source copy, synthetic fixtures. Signed browser and standalone used separate sequential single-worker sessions, then backend SQLite and disposable PostgreSQL. One graph worker per database.

| Run under ../work/g5 | Pass | Fail | Exit |
|---|---:|---:|---:|
| Focused portraits.spec and guides.spec |9|0|0|
| Full standalone Chromium |48|0|0|
| Full signed integration |24|0|0|
| Full backend |362|0|0|

434 full functional passes, no reported skips. Exclude overlapping focused and additional experiments. python verify.py focus 39901 portraits.spec guides.spec, python final.py (Playwright test --workers=1, signed uses playwright.integration.config.ts) and pytest -q --tb=short via suite.py. Times 18.695, 110.659, 172.502 and 220.87 seconds respectively. See focus.log, standalone.log, signedAll.log, runs.log and full.log. No deadline changes.

Initial full-source build succeeded. Packaging review showed runtime lacked src. Changing to build-only dynamic imports first failed with MODULE_NOT_FOUND on the extensionless admission module (failed-dynamic.log, exit 1). Explicit .ts imports and TypeScript support fixed it. Corrected npm run build, typecheck, lint, npm ls --offline --all and generate:api with byte comparison exited 0. Local next start without src returned login 200 and shut down. Not Docker verification. Node module-type reparse warning retained.

Ruff check, Ruff format --check (183 files), uv lock --check --offline, uv sync --locked --offline --check and FastAPI OpenAPI comparison all exited 0. Offline checks verify consistency, not advisories. No dependency or lockfile changes.

## Isolated measurements

Local scratch controller ../work/g5-demo/run.py prepare built 49 geometric fixtures from the generated catalog, a test-only approved metadata digest and a denial-event bridge. These files are excluded from the project. run.py measure executed signedBase5, signedEmpty5 and signedFixture5, one pass each, exit 0 each. run.py nav ran signedNav5, one pass, exit 0. Synthetic navigation check confirmed mounted count and logout/account B removal. Logs live under ../work/g4, ../work/g5 and ../work/g5-demo respectively. Not included in 434. The initial build-only module failure remains recorded above. No failed functional runs in this milestone.

## Finalization evidence

Review-v2 production-mode local Next build 0. Separate one-worker signed runs under ../work/g5-art with synthetic learners and disposable backend. signedReviewFull 24/24 (3.1 min), signedArt 2/2, signedCapture 1/1 and signedInterrupt 1/1. Separate unchanged release-policy copy ../work/g5/finalArtT09.log 9/9. Zero failures or skips and exit 0 each. Hash, alpha and size inspection and release denial scripts exit 0. No backend, dependency or release code modifications for this pass. Preserve original totals separately.

## Conditional closeout · review-v3

Isolated ../work/g5-qc. First export wrapper exited 1 writing scratch manifest before directory copy completed. Preserved repack.log. After copy, repack2.log and production-mode review build passed. A status probe preceded signedQC.log creation. Completed signedQC single-worker run 4/4, no failures or skips, exit 0 in 82.797 s harness time. Capture, interrupt, mobile lifecycle and navigation/account tests only. Integrity and actual release denial passed. Preserve 434 and 37 separately. No production source or configuration delta in closeout.
