# 03 · Retrieval and knowledge architecture

## Current baseline

[Classroom retrieval](../../apps/api/classroom/study_retrieval.py) reads authorized source pages, forms windows up to 800 characters with boundary handling, counts distinct overlapping terms, sorts ties by document, page and offset and returns at most six passages from up to five selected documents. Source IDs bind document, extraction version, page and offset. [Tutor](../../apps/api/classroom/tutor.py) selects numbered excerpts and checks generated references. [Study contracts](../../apps/api/classroom/study_contracts.py) include text, PDF, DOCX and PPTX. Keep durable intake, original retention, leases, deletion checks and page-based citation identity. A lexical miss on a paraphrase is a plausible gap to measure.

## Upstream source path

- Intake S026 stages raw files with hashes and collision handling. S028 builds manifests. S030 selects parsing engines. The tree contains text_only, markitdown, pymupdf4llm, docling, liteparse, mineru, paddle and tika integrations. Code presence does not imply installed engines, support for every extension, OCR approval or local-only processing.
- The LlamaIndex route S035–036 uses a document loader with page metadata and a SentenceSplitter. It separates figure metadata from token-sensitive processing. Compare sentence boundaries against our windows on long paragraphs, tables and page breaks. Preserve original page coordinates through normalization.
- S037 filters nonmatching BM25 hits and builds vector or hybrid retrieval. The hybrid branch uses QueryFusionRetriever with reciprocal-rank fusion. If BM25 is unavailable a warning and vector-only fallback can change the measured system. Log the effective profile. S038 normalizes vectors for inner-product search. Exact IndexFlatIP and optional HNSW trade search time against additional index state and approximate misses. Neither supplies an embedding model.
- S044 offers optional query rewriting with original-query fallback. S039 manages a cross-encoder worker. Both add latency and failure paths. Protect symbols, negations, language and selected-document boundaries. Never allow a rewrite to expand permissions. Record provenance and compare both queries offline.
- S045–046 resolve source references, pages and figure labels. S097 shows retrieved figures. Combine stable ID, revision, page and offset with verified supporting text. A label such as Figure 2 can recur across chapters. Do not turn a filename or generated label into access authority.

## Alternatives and decision

| Approach | Cost and coupling | Educational benefit to test | Disposition |
|---|---|---|---|
| Current lexical | Low CPU, no index service | Exact terms and predictable page references | Keep as control |
| BM25 on authorized passages | Moderate CPU and corpus statistics | Rank rare course terms over generic overlap | First retrieval experiment after metrics review |
| LlamaIndex plus FAISS | Native libraries, embedding model, RAM and index synchronization | Paraphrases, acronyms and multilingual queries | Defer until quantified misses justify complexity |
| Hybrid rank fusion | Two candidate pools, stable IDs and deduplication | Recover exact notation and semantic variants | Compare only after independent component tests |
| LightRAG S040, S117 | Extraction, graph writes, caches, locks and batch policy | Connections across a large course | Defer. Require relation-level deletion and cost model |
| GraphRAG S041 | Local project artifacts, indexing pipeline and provider calls | Cross-document themes | Defer. Test provenance and scope of summaries |
| PageIndex S042–043, S116 | Cloud or OSS lifecycle and model-guided navigation. OSS support check restricts input to PDF | Hierarchical textbook questions | Defer. No remote document transfer or page reasoning calls |
| Reranker or rewrite | Model runtime, memory or paid provider | Improve ordering or failed terminology | Defer. Require latency and factual-preservation evidence |

## Index lifecycle and withdrawal

S027 reports completed, partial, failed, cancelled and interrupted states with a filesystem lease check. S033–034 model embedding signature and ready versions. In S107 around 699–730 the pipeline checks persisted dimensions and verifies sources before version metadata publication. The recovery handbook describes protection of previous queryable versions. This is a design claim across engines. Crash consistency was not exercised.

S029 delete_kb_file validates writable KB and raw target, explicitly calls remove_document for PageIndex variants and otherwise relies on S106 removal, indexed-hash bookkeeping and best-effort parse cache reclamation. The route returns was_indexed. Ordinary raw removal is insufficient to guarantee immediate vector purge. Never import that lifecycle unchanged.

If approved later, bind each generation to owner, source version, extraction and embedding signatures. Stage privately, verify checksums, compare the authoritative generation and lease in a transaction, then switch a single active pointer. Tombstone first and recheck ownership at retrieval, citation access and publication. A previous index must exclude withdrawn IDs even after rollback. Sweep vectors, figures, cache and stale staging files. Test crash before and after activation, concurrent delete, reupload, tenant collisions and restore before enabling any index. See [evaluation](04_RETRIEVAL_EVALUATION_SOURCE_ANALYSIS.md).

S032 applies maybe_rewrite near 172 and exposes a separate SmartRetriever path near 372. S125 gathers multiple searches and aggregates passages. This can change request count and ranking semantics. In S037 around 352-367 the configured model determines whether to call rerank_nodes. S039 can return the requested prefix on a scoring exception. Log this fallback separately. S045 resolves a KB document under current access, requires PDF and checks its digest before rendering. Adapt the integrity check independently of filesystem storage.
