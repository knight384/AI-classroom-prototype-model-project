# 11 Functional Regression And Security Verification

## Windows verification

The original backend suite passed 357 tests in 910.13s with SQLite and an isolated PostgreSQL cluster. Exit 0 and clean shutdown. An initial launcher attempt exited 1 before tests because DR_PG_BIN was missing. Set the local binary directory and reran without changing tests. Ruff lint, formatting (182 files), offline uv lock and sync checks passed, 77 resolved and 75 installed. FastAPI OpenAPI regenerated in memory matched the committed JSON. Regenerated TypeScript matched after newline normalization.

Next production build exited 0 in 57.210s. Initial lint and type checks exited 0 in 32.252s and 22.367s. Production tests used an isolated web copy with the installed 5C modules. No network install. No live provider or hosted CI claim.

## Diagnostics and reruns

- Initial new standalone checks had one pass and one failure (25.322s, exit 1). The new test expected manual intervention on a dropped fetch. The client maps a drop to 503, which polling retries. The corrected case checks automatic recovery, then a 502 and explicit same-lesson retry. Two passed in 37.844s, exit 0. Signed board case passed in 50.280s, exit 0.
- First complete standalone run had 42 passes and one failure (379.335s, exit 1). The guide assessment case was still Queued at the five-second Practice assessment check before switching guides. The complete sequential rerun passed 43 in 173.690s, exit 0.
- First complete signed run had 16 passes and one failure (445.355s, exit 1). The generated visual heading missed its five-second check. The local trace shows POST 202 and three GET 200s taking 461, 1985 and 1051ms. The last response ended about 5.5 seconds after acceptance. The exact host or scheduling cause is unconfirmed. The new signed board and dashboard continuity cases passed in this run.
- No assertions skipped, deadlines increased or automatic retries added to the suite. Focused and preliminary results overlap complete suites.

The assessment fixture exercises lost acknowledgment with and without server acceptance, duplicate clicks, tab conflicts, session expiry, omission focus, released scores and recovery without early keys. Signed cases cover an actual worker, history, targeted review and clearing learner memory. New tests verify unsent choices disappear on reload, same-lesson recovery, mismatched board fallback, preserved guide selections during practice and zero presentation mutations. No changes to authentication, checkpoint persistence, provider behavior or grading.

## Final results

Sequential signed regression passed 17 in 347.379s, exit 0, including the previous visual timeout. Complete totals are 357 backend, 43 standalone and 17 signed, 417 passes with no failures or skips in the successful runs. Final ESLint, TypeScript and offline npm ls all exited 0. No change to application code or original tests between those full browser runs.

## Targeted performance closeout

The sole application change since the provisional 417-pass checkpoint is the existing Reviewed topics Link in lesson-reader.tsx. Its destination and originating lesson are unchanged. Next can fetch the catalog route shell earlier. No change to scoring, browser storage, authentication, worker, schema, dependencies or visual content. No additional provider invocation is involved in this route.

| Remediation verification | Outcome | Exit | Seconds |
|---|---|---:|---:|
| Next production build | pass | 0 | 214.533 |
| ESLint | pass | 0 | 93.171 |
| TypeScript | pass | 0 | 58.280 |
| Standalone assessment, guides, accessibility and workspace | 22 passed | 0 | 218.606 |
| Signed classroom and guide session | 5 passed | 0 | 102.478 |

No failures or skips in the targeted suites. The regenerated TypeScript contract matched. The 27 cases overlap the earlier regression suite. No new full backend or platform run was warranted by this client link change. Earlier failures, reruns and successful totals above remain part of the record. Performance probes are separate from functional counts.
