# 03 · Adaptation boundaries

This table covers all previous B entries. See [02](02_CATEGORY_A_SOURCE_DEPENDENCY_ANALYSIS.md) for the three original A entries. Each row inherits its [matrix decision](01_FINAL_SOURCE_REUSE_CANDIDATE_MATRIX.md), [exact static imports and nearby test](14_SOURCE_EVIDENCE_INDEX.md) and [proposed destination](10_SOURCE_LICENSE_AND_PROVENANCE_MANIFEST.md).

The runtime column traces material dependencies beyond the import statement. Offline helpers have no authorization of their own. Restrict them to bounded synthetic input, no network, and temporary test storage only. Web views use the active authenticated account through our gateway. Their client state confers no access. Never persist source bodies or provider configuration in the browser. File and knowledge services need server-side owner resolution before reads. Where no external service is specified, none is authorized for adaptation. Existing upstream assumptions must be replaced with these rules.

| ID | Observed coupling and execution inputs | Local seam or rejection test | Verification group |
|---|---|---|---|
| S027 | File lock and run JSON, KB scope from caller, optional process check | Lost lease can appear interrupted. Map existing JobState only, never infer from clock | V2 |
| S033 | Provider binding, URL, model, dimension and local metadata, no owner key | Reject mismatched versions. Require owner and extraction generation before considering vector state | V2 |
| S034 | KB directory → provider probes → pipeline modules, caller access | Missing or corrupt output cannot justify fallback to withdrawn data. No vector index today | V2 |
| S035 | Files → parser and image cache → possible caption model, workspace scope | Parsing exceptions and image disclosure. Keep bounded local extraction, gate any binary parser | V2 |
| S037 | LlamaIndex nodes, BM25 snapshot, optional reranker, caller-filtered corpus | Silent profile changes distort comparison. Isolate positive-score rule behind offline ranking port, fail if backend missing | V2 |
| S045 | KB access resolver and file digest, PDF rendering downstream | Access revocation or digest mismatch raises. Replace resolver with owner-bound page lookup, never return paths | V3 |
| S046 | Regex subset pure. Module imports visual assets and file helpers | Repeated labels ambiguous. Extract only after unique page binding exists and review regex dependencies | V3 |
| S049 | Pydantic and JSON/JSONL files, local operator only | Reject duplicate and blank IDs, bound paths and extend cases through separate manifest | V1 |
| S050 | Injected search or lazy rag_tool → provider, KB name assumes authorized corpus | Replace default path with mandatory local adapter. Classify exceptions, prohibit answer fallback | V1 |
| S051 | In-memory query results → metrics, runner and serialization | Failed rows omitted. Keep counters but replace denominator policy and redact output | V1 |
| S052 | Mapping or report → metrics and formatter, no account context | Guard mismatched cases, failure sets and scorer versions before comparison | V1 |
| S065 | Memory document IDs and snapshot entity markers in Markdown, scoped upstream | Missing markers lose links. Use existing typed evidence IDs instead of scanning learner prose | V5 |
| S073 | SQLite queries against practice tables and local day bounds, caller-selected DB | Invalid range raises. Use existing owner-filtered projections and test DST on both databases | V5 |
| S079 | FastAPI → material store, learning grants, filesystem and captions | Revocation and stale selections require new typed anchors. Do not import router | V3 |
| S083 | Path service, notebook index and records, optional LLM summary | Corrupt index, duplicate private copies. Retain transactional notes and source references | V5 |
| S090 | Socket, command IDs, workspace scope, timers and reconnect policy | Sequence gaps and acknowledgment races. Test our receipt polling without WebSockets | V6 |
| S093 | React state → picker shell, i18n, personas API, account defaults | List failure looks empty. Inject reviewed local choices and separate failure state | V4 |
| S094 | Device hook, reader types, dynamic speech controls, parent writes | Lost focus and failed save. Adapter emits confirmed range only, add keyboard actions | V3 |
| S096 | ReadingContext, outline and API material models, workspace ownership | Deleted material invalidates navigation. Map only authorized locators, omit removal controls | V3 |
| S097 | Stream events → binary source hook and preview, authenticated media | No approved figure endpoint. Defer binary fetch and revoke object URLs on withdrawal | V3 |
| S098 | Knowledge helpers and localized Next links, parent run state | Provider errors may contain paths. Bind only sanitized learner statuses, no destructive retry | V6 |
| S099 | Embedding controls and knowledge configuration, administrative writes | Reject student-facing provider change and reindex authority. Show readiness only | V6 |
| S100 | Learning index hook, workspace links, create menu, localization | Loading and failed index are separate. Use our dashboard reads and retry scope | V6 |
| S101 | App shell context, Next routing and dynamic imports, workspace state | Stale session after delete. Retain local responsive shell and focus restoration | V6 |
| S102 | React state and notebook API records, scoped lists | Clear stale selected IDs on account switch. Inject local note identity and request generation | V5 |
| S103 | Filter subset, bank scope types. Enclosing hook uses notifications and notebook API | Unsupported scopes can widen query. Allowlist released items only and deny unknown filter | V5 |
| S112 | SSE parsing, workspace APIs, optional summary, persistent records | Cancelled stream may leave work. Keep local revision checks and explicit receipt | V5 |
| S119 | Session protocol → dynamic mastery or general memory builder | Reject replacement of local context authority. Prevent epoch and persona instruction leakage | V4 |
| S121 | Session API, transport, workspace resources and UI context | Reject whole chat state replacement. Preserve signed gateway and authoritative retries | V4 |
| S130 | pytest, temporary JSON files and eval reexports | Replace order-based IDs with fixed fixtures. Test duplicate and blank rejection | V1 |
| S131 | pytest and matcher reexports, in-memory strings | Add incorrect owner, formula and distractor failures before accepting approximate overlap | V1 |
| S132 | pytest and eval package exports, pure hit lists | Retain parity cases and add independent multi-hit and denominator checks | V1 |
| S133 | Injected search, eval imports and mocks, default tool binding | Redirect fixtures to a local fake transport for error tests only. No real providers | V1 |
| S134 | Report objects and eval exports, no account context | Keep scored-only as diagnostic. Assert failures reduce primary aggregate | V1 |
| S135 | Serialized reports, epsilon handling and eval imports | Preserve signed changes. Fail incompatible manifests before calculating deltas | V1 |
| S136 | Async pytest, monkeypatch, temporary KB and LlamaIndex pipeline | Native stack unjustified. Simulate error envelope locally, keep native reproduction deferred | V1 |
