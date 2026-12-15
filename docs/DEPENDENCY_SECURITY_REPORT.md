# Dependency security review · 2026-12-13

Run `apps/api/.venv/Scripts/python.exe tools/locked_inventory.py` from the root after locked sync. It inventories both lockfiles, checks Python releases via OSV, retrieves PyPI parent metadata and exits 1 on findings. Treat network errors as blocked. Separately run `npm.cmd audit --package-lock-only` in apps/web. Review unknown and compound licenses before distribution.

The [CycloneDX inventory](evidence/locked.cdx.json) contains 363 unique package versions, including optional dependencies. Version-specific PyPI metadata filled four initially missing labels (aiosqlite 0.22.1 and fsrs 6.3.4 MIT, colorama 0.4.6 BSD family, httpx2-jsfetch 1.0 BSD-3-Clause). All 363 have labels. Verify exact license texts and redistribution obligations separately. The [OSV and PyPI snapshot](evidence/pre-upgrade.json) covers 76 public Python releases. npm reported zero vulnerabilities (exit 0). Python reported four findings (exit 1). The returned records supplied no numeric severity. Engineering treats the memory safety and integrity risks as release blocking.

| PYSEC-2026 | Affected orjson versions inclusive | Exposure |
|---|---|---|
| 4403 | 2.0.10 through 3.13.0 | Decoded object keys can be substituted |
| 4404 | 3.12.0 and 3.13.0 | Heap overflow serializing strings followed by numbers |
| 4405 | 3.5.0 through 3.13.0 | Released memoryview decoding can access freed memory |
| 4406 | 3.8.4 through 3.8.9 and 3.10.6 through 3.13.0 | Heap overflow closing nested arrays |

The baseline lock contained orjson 3.13.0 through langgraph-checkpoint-postgres 3.2.1, langgraph-sdk 0.4.14 and langsmith 0.16.3. PyPI's latest orjson is affected. SDK error and stream decoding and optional tracing are potential paths. The application uses local graph orchestration and psycopg JSONB. Direct learner control of the affected memoryview operation remains unproven. Leave remote tracing disabled. [Reachability review](SECURITY_AND_PRIVACY_REVIEW.md)

Current parent releases 3.3.0, 0.4.17 and 0.16.12 respectively use meteorjson. Its upstream describes a temporary maintenance window ending May 31, 2027. Require an independent review of the fork, its maintenance horizon and checkpoint compatibility. The backend maintainer must repeat this audit after lock changes and before pilot, with mandatory failure on findings or missing feeds. [Upstream](https://pypi.org/project/meteorjson/)

## Candidate resolution

The tested uv lock upgraded the three parents together and replaced orjson with their declared meteorjson 3.13.0 dependency. No application serializer override or database migration was necessary. Clean candidate sync installed 75 packages. The [second audit](evidence/python-audit.json) matched zero OSV entries across 76 Python releases, exit 0. The lockfile npm audit also exited 0. This clears the four original package matches. Independent fork review and a supported migration path before the stated maintenance deadline remain required for release.

## PR #26 follow-up · 2026-12-13

Parsed uv.lock at 43fc169. The three candidate parents above reference meteorjson directly. Compared URL and SHA-256 for all 12 locked artifacts with [version-specific PyPI metadata](https://pypi.org/pypi/meteorjson/3.13.0/json). All matched. Published December 9, 2026. Source SHA-256 0e88f4df859e88580cda521e9c84a22260f35cddd94fe9be91b2938e6ba35cdd. [PyPI provenance](https://pypi.org/integrity/meteorjson/3.13.0/meteorjson-3.13.0.tar.gz/provenance) identifies trailofbits/meteorjson, artifact.yaml, environment pypi. Signature and reproducible build verification remain outstanding.

[Release notes](https://github.com/trailofbits/meteorjson/blob/main/CHANGELOG.md) describe collision-safe key handling relevant to 4403 and output size and allocation checks relevant to 4404 and 4406. They do not explicitly map the latter two sequences or confirm released memoryview handling for 4405. Require independent patch and regression review of all four before pilot. No security clearance follows from a package rename or zero feed matches.

[Installed release metadata](https://pypi.org/project/meteorjson/3.13.0/) classifies the fork as alpha, Python >=3.10, MPL-2.0 AND (Apache-2.0 OR MIT). Preserve license and attribution files. Before distributing binaries have counsel verify the selected permissive terms, notices and access to corresponding MPL-covered sources including modifications per the [Mozilla FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/).

Trail of Bits states maintenance ends May 31, 2027. Backend owner should review monthly and on any advisory, identify a supported parent-approved successor by March 1 and test locked artifacts, SBOM, cross-version resume, rollback and full regression by April 30. Require independent signoff before cutover. If none qualifies, block release and retire affected execution before support ends. Do not alias or force an unreviewed serializer.

15 December 2026 local refresh. All 363 component versions retained license labels, 76 Python lookups returned no reported findings, and the npm package-lock audit reported zero vulnerabilities. Both commands exited 0. No dependency versions changed. The independent fork review remains required.
