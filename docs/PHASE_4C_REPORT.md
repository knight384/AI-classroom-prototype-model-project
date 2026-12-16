# 4C · Infrastructure

## Owner decision of 16 December 2026

Preserve the pinned recovery and scan-only controllers unchanged. Both synthetic restorations passed. The prior native failures and incomplete Scout attempts remain open. Reassess image pins, assets, dependency inventories and compatibility at Phase 5 handback.

[Deferred verification register](DEFERRED_VERIFICATION_REGISTER.md) governs DV01–DV14 after Phase 5. Production and pilot remain **NO-GO**. Continue dependency checks, security regressions and serious vulnerability remediation throughout. One graph worker per database.

## Earlier record

## Candidate evidence after 6c7188f

Both [owner reports](evidence/phase4-candidates.json) confirm encrypted restore, paused and completed application rollback, and nine scoped removals each. Both overall commands exited 1 because Scout remained incomplete. Use only the [scan-only procedure](PHASE_4_CANDIDATE.md). The intermittent native failures remain unexplained. Production and pilot remain NO-GO.

## Verified hardened host run

[Sanitized runtime record](evidence/phase4-hardened.json) for afb1fb2bbdf010e4fdee5693f234760c03be066c. The owner ran hardened.py --run, exit 0. Recreating git archive for apps/api, apps/web and infra/staging matched b56919b3c080c6d187aee7ad9015903ec5896f8bf3cd20c1cfd3540ce7d1bd1f. All 14 discovered signed cases passed, Playwright exit 0. Service IDs matched. Project down and all three tag removals succeeded. Scan was not run.

| Role | Original image ID | Observations |
|---|---|---|
| Production API | sha256:fba79cc362cf0c013e1d0974f0d990d093aa352319415efd84a202a3cfc014ed | classroom, UID 1000, 69 distributions, initialization |
| Production web | sha256:ca2f1bc3f88afd741b77322777cb11a316a5d6e5ccf6db283b7f58550e790b5b | node, UID 1000, 41 packages, synthetic browser authentication |
| Test fixture | sha256:eec205b9d3a989b64c2885356ec8cee8641023718e3274d88fad6f498143a1d2 | classroom, API and worker during signed tests |

Both production probes passed runtime, lock, tool exclusion, layout and import checks. API timezone checks passed. Signed integration does not establish full production entrypoint acceptance. The owner's operational observations supplement the JSON. Docker 29.7.2 Linux x86_64, loopback 60620, schema 0023_mock_exam_attempts, both initializers exited 0. Local stopped-worker alert, outage 200/503/503, recovery and final health 200/200/200, API and worker restart succeeded. Cleanup removed seven containers, two networks, one volume and three tags.

The previous filtered native copy contains @img/sharp-win32-x64 and @next/swc-win32-x64-msvc. The unchanged lock permits @img/sharp-linux-x64, @img/sharp-libvips-linux-x64 and @next/swc-linux-x64-gnu on Linux glibc x64. That substitution would yield 41 instead of 40. The original report omitted the package list, so the specific delta cannot be established from the count. A new inventory describes only its rebuilt image.


## PR 29 runtime closeout

The active feature branch, main and origin/main matched b97643c001bc01c8fad02d3966a31e9085593281 at entry. No uncommitted changes or unpublished work against main. The tracked feature branch lagged by the merge commit alone. The owner verified [Foundation job 152237635104](https://github.com/knight384/AI-classroom-prototype-model-project/actions/runs/49454990459/job/152237635104) with 285 backend, 27 standalone Chromium and 14 signed integration passes (326 total). The previous Node 20 warning was resolved. That run predates this controller.

[Host procedure](PRODUCTION_DEPLOYMENT_GUIDE.md#pr-29-hardened-runtime-verification) prepared. Docker Desktop denied access to dockerDesktopLinuxEngine from the sandbox. Docker Scout v1.24.0 responded to a version query. No standalone Trivy, Grype, Syft or Snyk executable was found on PATH. No tools were installed. No vulnerability assessment ran. Review scanner credentials, data sharing and billing before authorizing image analysis. A lock audit cannot substitute for scanning the built layers.

Historical synthetic integration and recovery remain valid for their recorded inputs. From cf69f8f to b97643c the migration tree, workflow, storage, Python lock and schema are unchanged. Note and tutor response validation and both runtime recipes changed. Preserve the prior synthetic recovery result. No repeat is needed to validate the controller. To assert candidate-specific recovery or release rollback, separately test the actual hardened candidate digest against an approved compatible previous image, add a source-linked tutor or note readback, and validate the withdrawal path. Running the old fixed-revision recovery command again cannot supply that evidence. The historical prior is still UTC-only.

The [Phase 5 handover](PHASE_5_HANDOVER.md) is planning only. Independent education, security, privacy, accessibility, production operations, capacity and pilot decisions, live Gemini and Supabase, physical voice, formal Phase 2 approval and distributed checkpoint fencing remain open. Keep one graph worker per database. Video deferred, podcast and OCR undecided. No deployment or real enrollment. **Production and pilot NO-GO.**

### Local controller evidence

The initial source check stopped during uncommitted test development. After commit, discovery succeeded but one Compose config subprocess timed out. A separate native API probe also timed out. The isolated repeats passed without changing deadlines. Host contention is unconfirmed.

- Controller fc672fc, Windows, Python 3.12. From apps/api with PYTHONPATH .;tests;../../infra/drill the hardened, preflight and fixture modules passed 30 cases in 136.83 s, exit 0. These include negative controls for root execution, malformed reports, development tools, incorrect service IDs and incomplete browser counts. Ruff and Node syntax passed.
- Sanitized local file classdrf31dacfc67b04834957af550449eaac7-runtime.json, mode check, exit 0. The controller matched the existing staged client, listed 14 cases and verified the requested loopback-to-ingress mapping on 61981. Compose render took 3.221 s. This did not publish the port. Docker info exited 1, permission denied. No containers were created.
- Separate native checks exercised the Python probe on the disposable locked no-dev environment (69 packages, package-only timezone lookup, exit 0) and the Node probe against a previously filtered production copy (40 packages, exit 0). Windows lacks Linux UID calls. The local adapter substituted null for Python and a test value for Node. Neither verifies a container user. Production probes have no UID override.
- No PR 29 regression or expensive Docker drill was repeated. No scan, candidate runtime pass or candidate rollback is claimed. For final image verification use the owner procedure above and preserve the report from mode run.

## Final synthetic checkpoint, 14 December 2026

**Disposable engineering complete. Production and pilot NO-GO.** The owner reported exit 0 for the focused 2/2 and full 14/14 Linux integrations and for the separate recovery command. The two earlier integration failures (1/14 and 12/14, exit 1) remain below. The exact historical cause remains unconfirmed.

Reviewed local report `classdref70092488b541deaeb7ad72178c9c31-recovery.json`, SHA-256 `e1d4e2b77825d9bbcb7ad4cba0ca018d8ac22897356a9c0a2843e16d3dad72fb`. The steps array contains 16 successes including the Linux preflight and 15 subsequent stages. All eight recorded probe exits were 0. Both rollback flags and overall pass were true. Label-checked removal succeeded for two database containers, two volumes, two internal networks and two image tags. Probe containers used automatic removal.

| Role | Git input | Inspected image ID |
|---|---|---|
| current | `cf69f8f97777666c1cd0445da8741f3b8609b0f3` | `sha256:6efe92d695abc8cf0a39449e36b9d42943b0cd4e98d678cff73907cbaa96cf9f` |
| prior | `d5a5d4bbefc3826b885fcee552b34134a2d7c0c5` | `sha256:b801ccc05c18a2d3340c0312b44c410431c1623172111534d1e6afe6b5711bdd` |

Both images used classroom and schema 0023_mock_exam_attempts. The runner builds from pinned Git archives and runs by inspected ID. b778697 identifies the repository containing the harness. It was never the image revision. Comparing cf69f8f to b778697 found no changes under apps or infra/staging, including application code, migrations, both dependency locks, runtime recipes, quiz and workflow fixtures. Existing Compose, relay, preflight, browser and fixture inputs were unchanged. The delta comprised six documents, Python advisory metadata and four recovery modules including the mounted probe. The prior image is qualified only for UTC readback.

[Assertion review](DISASTER_RECOVERY_GUIDE.md#verified-assertions) | [Timing boundaries](PERFORMANCE_BENCHMARK_REPORT.md#recovery-measurements) | [Image review](PRODUCTION_DEPLOYMENT_GUIDE.md#image-review)

## PR 28 regression decision

The timezone lock and signed alias tests preceded the successful 264 backend, 24 standalone Chromium and 14 native integration results. The owner subsequently exercised the unchanged browser inputs in Docker. The recovery harness is isolated from these paths. Retain those results, the two native recovery passes, earlier 20 drill passes, 19 controller passes with one deselection, 76 Python advisory checks without findings and zero npm findings. No live calls or Docker reruns were needed.

Fresh checks at b778697 plus documentation edits all finished with exit 0.

- All 20 infra/drill tests passed in 116.01 s with disposable native PostgreSQL. Ruff lint and formatting covered 165 Python files.
- Staging topology, disposable Compose --check and Node relay syntax passed.
- ESLint and Next type generation with TypeScript passed using the existing staged dependency installation after comparing all tracked web files including the lock, normalizing line endings. Initial checkout scripts exited 1 for missing binaries. Creating a junction was denied and the offline install exited 1 on a cache miss.
- All 59 relative links in changed documentation resolved. The 26-file branch review included path checks and signature scanning of added lines across commits for common tokens, credentials, private keys and Windows user paths. No matches. This is a limited scan, not independent security approval.

## Historical evidence in execution order

On 2026-12-13 the static staging topology passed. Docker Desktop reported a missing Linux engine pipe. Image builds, container scanning, restart health, alert delivery and coordinated restore remain blocked. [Staging runbook](PRODUCTION_DEPLOYMENT_GUIDE.md) · [Recovery drill](DISASTER_RECOVERY_GUIDE.md)

PR #26 follow-up checked docker --context desktop-linux info once. Missing dockerDesktopLinuxEngine pipe persists. No Docker builds, restores or runtime acceptance. The separate [local recovery rehearsal](DISASTER_RECOVERY_GUIDE.md) passed on two engines. Encrypted off-host restore, persistent withdrawal ledger, operational RPO/RTO, prior application deployment rollback and container failover remain open.

## 2026-12-14 · PR #27 follow-up before host execution

The owner confirmed Docker Desktop 4.86.0, Linux AMD64 client/server 29.7.2, Compose 5.3.1, WSL 2 and hello-world on the host. Inside Codex the desktop-linux info probe returned permission denied on dockerDesktopLinuxEngine, exit 1. The prior missing-pipe diagnosis no longer applies. No containers, images, volumes or networks were created or changed by this session. No Docker build IDs, timing or container capacity results are available.

[Host procedure](PRODUCTION_DEPLOYMENT_GUIDE.md) prepared without changing staging. Both staging and disposable Compose topology checks passed, exit 0. The test-only monitor and fixture preparation passed 2 tests in 7.55 s, exit 0 with the API pytest configuration. The first 2-test run passed in 6.17 s with an unregistered marker warning when the API configuration was omitted. The idle probe used the real worker loop with SQLite and simulated admission loss. No live notifications were sent. [Encrypted archive and prior application checks](DISASTER_RECOVERY_GUIDE.md) passed locally.

Blocked until host execution are image builds, runtime initialization, synthetic container browser verification, single-worker observation, in-place reconnect, shutdown and container metrics. Container backup and prior image rollback require a further dedicated drill even after the runner passes. Do not count the local cold rehearsal as container, off-host or production acceptance. Preserve one graph worker per database and NO-GO.

### Native regression evidence

The application and web sources remain unchanged from d5a5d4b. Opt-in drill modules are verified separately. Windows Python 3.12 locked environment, fresh disposable PostgreSQL and SQLite, python -m pytest -q --tb=short passed 264 in 349.99 s, exit 0. Native Playwright with one worker and matching staged frontend passed 24 standalone in 1.3 min and 14 signed integrated in 2.1 min, both exit 0. Each completed suite had zero failures and skips. A relative path launcher error prevented the first integration invocation after a directory change. The successful independent invocation used an absolute script path. Local logs under the sibling work directory are p4c-full.log, p4c-standalone.log and p4c-integrated2.log. No container scenarios executed. Ruff lint and format passed for the API and drill. The unchanged frontend was not rebuilt locally.

## First owner Docker Desktop run and correction

Owner-supplied results at 67189ab for classdr00e3efd7171b4280ba87ca5fc3362373. Configuration exit 0, actual run exit 1. No separate full transcript was available for this review. [Build and resource measurements](PERFORMANCE_BENCHMARK_REPORT.md). API and fixture ran as classroom, web as node. PostgreSQL 18.7 initialized. Both migrations and checkpoint initialization exited 0 at revision 0023_mock_exam_attempts. API, DB, worker and web became healthy. All three initial probes returned 200. Stopping the worker emitted the local alert. During the database outage live stayed 200 and ready and queue returned 503. All three recovered to 200. API restart and worker recovery passed.

CSV parsing passed. The 13 browser-dependent scenarios failed with net::ERR_CONNECTION_REFUSED at 127.0.0.1:52317. The web status showed only 3000/tcp. The owner confirmed cleanup of six containers, one volume, one network and three application image tags. The original container inspection is unavailable.

Re-rendering the old Compose file with DR_PORT=52317 confirmed an explicit TCP mapping from 127.0.0.1:52317 to 3000. No second override was loaded. The web process listened on all container interfaces, its health check ran inside the container, and the runner supplied the same port to Playwright and AUTH_APP_ORIGIN. The failure occurred before browser authentication. Missing effective publication on the internal-only network is a plausible explanation. The precise Docker Desktop forwarding cause remains unconfirmed.

At 7383b46 the original services stay internal. A dedicated fixed-destination TCP forwarder joins a separate project bridge with gateway priority 1. No API or database publication. Docker inspection and bounded HTTP checks now gate the browser run. [Operator procedure](PRODUCTION_DEPLOYMENT_GUIDE.md).

From apps/api with PYTHONPATH set to .;tests;../../infra/drill, python -m pytest -c pyproject.toml -q ../../infra/drill --tb=short passed 13, zero failures or skips in 40.46 s, exit 0. This count includes the earlier two fixture tests. Missing, duplicate, wrong and wildcard mappings, changed service topology, HTTP redirects, refusal, errors, login and sanitized evidence were covered. Both topology checks, Ruff lint/format and node --check passed. A native host smoke test with temporary loopback addresses passed both real Next.js pages through the relay at port 58265. No Docker runtime access here. No corrected container integration result yet.

## Second owner Docker Desktop run · 470f2d8

The retained logs/drill/classdr1af7a64ad54144d689593c5b962364e8.json confirms Playwright exit 1, 127.0.0.1:57200 mapped to 3000/tcp, both initializers exited 0, API, database, web and worker healthy, ingress running. Owner reported both host HTTP checks passed twice, schema 0023_mock_exam_attempts, worker stop alert and API restart passed. Database outage returned 200/503/503 for live/ready/queue and recovery returned all 200. Connection refusal was resolved. The original networking mechanism remains unconfirmed. Owner confirmed removal of seven containers, two networks, the volume and three application tags.

12 passed, 2 failed in 5.3 min. The mobile deck test exhausted its 90-second deadline on Start spaced review. Goal saved did not appear within 5 seconds. No original Playwright output was found in the accessible temporary roots. No separate terminal attachment was available. The retained service snapshot contains no per-request results, so original write outcomes cannot be proven.

### Reproduction and correction

Native Windows Chromium returned Asia/Calcutta. Both the review queue and revision centre pass the browser timezone to the signed gateway. The backend resolves ZoneInfo before queue filtering. New cards have no reviews and are immediately due. The selected deck and card revisions key the review component. Exam creation validates the browser zone before persistence and checks the exam date in that zone. Goal saved requires a successful write response. Editing retains the goal zone and checks its revision.

[Debian Trixie core](https://packages.debian.org/trixie/all/tzdata/filelist) contains Kolkata. Calcutta appears in [tzdata-legacy](https://packages.debian.org/trixie/all/tzdata-legacy/filelist). The previous uv lock installed Python tzdata transitively only on Windows. The original image was removed, so this packaging gap is a supported explanation, not an inspection of that exact filesystem.

For the control, a disposable native server used a restricted system timezone path with UTC and Asia/Kolkata and disabled the Python fallback in that process only. Real signed Playwright navigation through the gateway reproduced both original failures at decks.spec.ts line 57 and exams.spec.ts line 18, exit 1. Card POST returned 201 and reread returned 200. SQLite showed one card and zero reviews. Queue and revision returned 422. Goal listing returned 200, goal creation returned 422 and no goal row existed. This was validation rejection in the reproduction. No evidence required changing scheduling, clocks, CSRF, authentication, component timing or assertion deadlines.

139b559 makes tzdata 2026.6 an unconditional locked dependency. The Dockerfile verifies Calcutta and Kolkata as the non-root user without OS zone data. The signed API suite covers alias parity, invalid-zone rejection, goal creation and replay. With the same restricted path and package fallback enabled, the queue returned 200 and goal creation returned 201. Native independent runs passed 1 in 23.1 s and 1 in 14.0 s, then both passed in suite order in 32.9 s, exit 0 each. Signed backend API tests on SQLite and PostgreSQL passed 5 in 69.06 s, exit 0. These checks overlap the regression suites.

### Focused runner and failure evidence · 553acb6

The new --focused selection runs both original tests via Playwright grep without adjusting timeouts, retries or assertions. The native full signed integration run with package fallback passed 14 in 3.4 minutes (exit 0). No containers were involved. A deliberate missing-alias negative control repeated the exam failure (one expected failure in 15.0 s, exit 1). The sanitized report correctly recorded exam-goals GET 200 and POST 422 in 152 ms, a visible rejection and no saved notice. No page text or learner data was retained. TypeScript passed. ESLint flagged the original fixture callback named use. Renaming it runTest resolved the issue. Repeat typecheck and lint passed in 29.28 and 52.03 s respectively, exit 0. The Linux uv dependency tree includes tzdata 2026.6 directly. Docker config --check --focused passed without an engine. The rebuilt image, focused Docker cases and full container run are unverified because the sandbox cannot open dockerDesktopLinuxEngine (permission denied, exit 1).

### Final local checks for 139b559 and 553acb6

Python 3.12, restricted system zone directory plus locked fallback, disposable PostgreSQL and SQLite. python -m pytest -q --tb=short passed 264 in 1168.46 s, zero failures and skips, exit 0. Locked offline sync, lock check, Ruff check and format (156 API files), staging verifier and focused Compose render passed. The full native integration suite used a separate loopback API and one worker. No production React or scheduling implementation changed.

A standalone run in the same PowerShell process immediately after the deliberate rejection test inherited BROWSER_INTEGRATION_DIR and BROWSER_API_PORT for a stopped server. The prior fixture key file was updated at standalone startup and failed assessment snapshots showed service unavailable. 12 passed and 12 failed in 5.9 min, exit 1. Rerunning in a fresh process with integration variables cleared passed all 24 in 2.2 min, 0 failures or skips, exit 0. Always isolate standalone and integration launcher environments. Local scratch logs outside Git include p4tz-full.log, p4tz-all.log, p4tz-standalone.log and p4tz-isolated.log.

### Second-run diagnostic recheck

The saved service snapshot confirms no observed crash or absent port mapping when captured. There are no request-level details in that file. The original image and browser traces are unavailable. A separate read-only interpreter now checks timezone resolution inside the API container before Playwright. Only boolean flags for three fixed zone names are persisted. Missing system aliases do not block the browser cases when the packaged fallback works. This does not change the running server or browser timezone. The probe cannot retroactively prove which files were in the previous build.

Local verification on December 14 passed 15 drill tests in 24.48 seconds, exit 0. This includes simulated absence of system zone files and rejection of unexpected diagnostic fields. Ruff lint and formatting and focused Compose rendering passed. Playwright --list confirmed exactly decks.spec.ts:40 and exams.spec.ts:3. Docker desktop-linux info still returned permission denied, exit 1. No new container results.

## Corrected host verification · 2026-12-14

Owner-reported results at cf69f8f. The attachment contained the run summary. No separate complete terminal transcript was available. Earlier 1/14 and 12/14 failures above remain historical evidence.

| Project | Port | Mobile review | Goal management | Result |
|---|---:|---:|---:|---|
| classdrbf4160b776ff41a5aadaa9ddef323cb9 | 61707 | 8.7 s | 6.1 s | 2 passed in 16.8 s, Playwright exit 0 |
| classdrb50deb43eaa542d4840212d34e96d19a | 65433 | 6.8 s | 5.3 s | 14 passed in 2.2 min, process 131.429 s, runner exit 0 |

Both runs built all three images, initialized PostgreSQL 18.7 and schema 0023_mock_exam_attempts with both initializers exiting 0. Loopback ingress and host root/login probes passed. The stopped worker triggered a local alert. Database outage returned live/ready/queue 200/503/503, recovery restored 200/200/200. API restart, worker recovery and final health passed. Each cleanup removed seven containers, two networks, one volume and three project tags.

Both local zones.json files were inspected. Asia/Calcutta lacked a system file but resolved at runtime and from the Python package. Asia/Kolkata and UTC passed all three checks. Neither file records the browser selection or numeric offsets. A separate local Python calculation for noon on 2026-12-14 gives +05:30 for both India identifiers and +00:00 for UTC. These are calculated offsets, not observations inside those containers. The corrected deployment passed. The historical rejection mechanism remains unconfirmed for the deleted image.

## Recovery engineering · 2026-12-14

The [separate host procedure](DISASTER_RECOVERY_GUIDE.md#phase-4c-synthetic-docker-recovery-and-rollback) leaves the verified Compose and browser paths unchanged. Both engine probes exited 1 before creating resources. Docker Desktop denied access to npipe:////./pipe/dockerDesktopLinuxEngine. No container dump, restore, image identity, rollback or runtime measurement was obtained here.

The initial drill suite passed 16 in 69.53 s. Adding historical readback exposed an extraction path failure on Windows (18 passed, 1 failed in 25.74 s, exit 1). A shorter temporary root passed 19 in 108.08 s. A separate controller test initially indexed the script path instead of the image argument (1 failed, 19 deselected in 17.71 s, exit 1). It now locates the image relative to the Python command. This test simulates Docker commands and exercises real child decryption. It cannot validate a PostgreSQL custom archive or engine behavior.

With DR_PG_BIN pointing to disposable PostgreSQL binaries, DR_ROLLBACK=1 and PYTHONPATH set to .;tests;../../infra/drill from apps/api, python -m pytest -q tests/restore_drill.py --tb=short passed SQLite and PostgreSQL (2 passed in 165.36 s, exit 0). This existing regression uses a cold copy and the earlier 43fc169 readback. The new PostgreSQL test loads d5a5d4b in child processes with the local environment, checks the accepted and completed stages and returns to current code. It rejects missing withdrawal evidence and admission before source removal. Its cold copy and shared Python dependencies are distinct from the pending two-image test.

Locked inventory refresh found 363 components with no missing licenses. The inventory already listed tzdata 2026.6, so its contents stayed unchanged. Python advisory refresh checked 76 with no findings and npm audit --package-lock-only --audit-level=low reported zero vulnerabilities, both exit 0. Independent security review remains required.

Final drill regression at the 624734c checkpoint used python -m pytest -c pyproject.toml -q ../../infra/drill --tb=short with DR_PG_BIN and the same PYTHONPATH from apps/api. 20 passed in 104.87 s with zero failures or skips, exit 0. The post-lint controller and fixture recheck passed 19 in 25.40 s, one cold application test deselected, exit 0. All passing suite invocations above exited 0. Repository Ruff check and format check passed all nine drill modules after lint fixes. Applying the separate API style configuration to the entire infrastructure folder also flagged four pre-existing long lines in preflight.py and run.py and formatting differences. Those verified integration files were left untouched. No production, dependency lock, browser or staging topology changes in this checkpoint.
