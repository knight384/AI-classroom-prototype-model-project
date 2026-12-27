# 01 · Decision matrix for the 39 shortlisted sources

Review disposition for this milestone only. No source adoption is approved. S numbers match the [original index](../phase-5a1/12_SOURCE_EVIDENCE_INDEX.md). Read each row with the corresponding [source and test evidence](14_SOURCE_EVIDENCE_INDEX.md) and [rights record](10_SOURCE_LICENSE_AND_PROVENANCE_MANIFEST.md). The first grade is historical. The revised vocabulary separates use of code from interface design.

| New | Meaning | Count |
|---|---|---:|
| A | Direct reuse of isolated functions behind a validated caller | 1 |
| M | Limited modifications to a named subset, including test-only candidates | 12 |
| I | Integration layer required, no module transplant | 9 |
| R | Reference only, no source copy | 9 |
| D | Deferred until dependency, evidence or security gate | 5 |
| X | Reject the reviewed integration boundary | 3 |

Only 16 A/M/I candidates concern product or evaluation logic and six concern test adaptation. Selection is by symbol and behavior. The 97 other prior rows remain outside this review.

| ID | Prior | New | Interface under review | Existing neighbor | Reason, change and failure condition |
|---|---|---|---|---|---|
| S027 | B | R | visible_run(kb_dir) → status or none | document service | Lost lease can appear interrupted. Map existing JobState only, never infer from clock |
| S033 | B | D | EmbeddingSignature.hash() | document service | Reject mismatched versions. Require owner and extraction generation before considering vector state |
| S034 | B | D | latest_ready_provider_version | document service | Missing or corrupt output cannot justify fallback to withdrawn data. No vector index today |
| S035 | B | D | LlamaIndexDocumentLoader.load | document service | Parsing exceptions and image disclosure. Keep bounded local extraction, gate any binary parser |
| S037 | B | I | build_retriever and matched-only predicate | document service | Silent profile changes distort comparison. Isolate positive-score rule behind offline ranking port, fail if backend missing |
| S045 | B | I | resolve_source(SourceRef) → PDF path | document service | Access revocation or digest mismatch raises. Replace resolver with owner-bound page lookup, never return paths |
| S046 | B | M | figure_labels(text) → labels | document service | Repeated labels ambiguous. Extract only after unique page binding exists and review regex dependencies |
| S047 | A | A | evaluate_hits(id,hits,count,k) → QueryMetrics | synthetic tests | Validate cutoff and IDs separately. Keep raw upstream convention as comparison only |
| S048 | A | M | RelevanceMatcher.match(text) → MatchResult | synthetic tests | Containment can miscredit wrong source. Bind IDs first and limit to secondary diagnostics |
| S049 | B | M | load_dataset(path,name) → EvalDataset | synthetic tests | Reject duplicate and blank IDs, bound paths and extend cases through separate manifest |
| S050 | B | I | RetrievalEvaluator.evaluate_case | synthetic tests | Replace default path with mandatory local adapter. Classify exceptions, prohibit answer fallback |
| S051 | B | M | EvalReport.scored and aggregate | synthetic tests | Failed rows omitted. Keep counters but replace denominator policy and redact output |
| S052 | B | M | diff_reports(baseline,candidate) → EvalDiff | synthetic tests | Guard mismatched cases, failure sets and scorer versions before comparison |
| S065 | B | R | refs_in_span_l2(entities,surface,text,range) | memory epochs | Missing markers lose links. Use existing typed evidence IDs instead of scanning learner prose |
| S073 | B | R | analytics(conn,timezone,days,now) | exam and revision | Invalid range raises. Use existing owner-filtered projections and test DST on both databases |
| S078 | A | M | selection_range(text,selection) → optional span | study previews | First match unsafe. Retain index mapping, enumerate all hits and abstain on ambiguity |
| S079 | B | R | Annotation via reading router | study previews | Revocation and stale selections require new typed anchors. Do not import router |
| S083 | B | R | NotebookManager.add_record and get_records | notes | Corrupt index, duplicate private copies. Retain transactional notes and source references |
| S090 | B | R | prepareCommand and TurnRuntimeClient | tutor polling | Sequence gaps and acknowledgment races. Test our receipt polling without WebSockets |
| S093 | B | I | PersonaPicker(open,initialPersona,onApply) | AgentPortrait | List failure looks empty. Inject reviewed local choices and separate failure state |
| S094 | B | I | AnnotationPopover highlight and note callbacks | study library | Lost focus and failed save. Adapter emits confirmed range only, add keyboard actions |
| S096 | B | I | SourceNavigator material selection | study library | Deleted material invalidates navigation. Map only authorized locators, omit removal controls |
| S097 | B | D | ragSourceFigures(events) and FigureCard | study library | No approved figure endpoint. Defer binary fetch and revoke object URLs on withdrawal |
| S098 | B | I | KbIndexFailureBanner props | study library | Provider errors may contain paths. Bind only sanitized learner statuses, no destructive retry |
| S099 | B | X | KbIndexVersionsSection and onReindex | study library | Reject student-facing provider change and reindex authority. Show readiness only |
| S100 | B | R | LearningDashboard() | workspace shell | Loading and failed index are separate. Use our dashboard reads and retry scope |
| S101 | B | R | SidebarShell session actions | workspace shell | Stale session after delete. Retain local responsive shell and focus restoration |
| S102 | B | I | useNotebookSelection() | notes | Clear stale selected IDs on account switch. Inject local note identity and request generation |
| S103 | B | M | buildQuestionBankFilter(scope, filters, search, sort) | exam UI | Unsupported scopes can widen query. Allowlist released items only and deny unknown filter |
| S112 | B | R | SaveToNotebookModal(open,onSaved) | notes | Cancelled stream may leave work. Keep local revision checks and explicit receipt |
| S119 | B | X | TurnContextAssembler._create_context_builder | workflow | Reject replacement of local context authority. Prevent epoch and persona instruction leakage |
| S121 | B | X | ChatStateAdapter start command integration | tutor polling | Reject whole chat state replacement. Preserve signed gateway and authoritative retries |
| S130 | B | M | Dataset loader test cases | synthetic fixtures | Replace order-based IDs with fixed fixtures. Test duplicate and blank rejection |
| S131 | B | M | Matching test cases | citation tests | Add incorrect owner, formula and distractor failures before accepting approximate overlap |
| S132 | B | M | Rank metric test vectors | offline oracle | Retain parity cases and add independent multi-hit and denominator checks |
| S133 | B | I | Async evaluator cases | test adapter | Redirect fixtures to a local fake transport for error tests only. No real providers |
| S134 | B | M | Report aggregation cases | test reporting | Keep scored-only as diagnostic. Assert failures reduce primary aggregate |
| S135 | B | M | Diff cases | regression comparison | Preserve signed changes. Fail incompatible manifests before calculating deltas |
| S136 | B | D | Native index failure envelope case | failure classification | Native stack unjustified. Simulate error envelope locally, keep native reproduction deferred |
