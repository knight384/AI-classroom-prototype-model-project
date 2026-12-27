# 09 · Frontend and package decisions

Static snapshots only. Local web lock resolves Next 16.4.6, React 19.3.0, TypeScript 5.9.3 and Tailwind 4.3.3. Reference web lock resolves 16.4.5, 19.2.3, 5.9.3 and 3.4.19 respectively. The two lock inventories contain 294 and 1,083 package records including roots. These counts cannot estimate shipped bytes. Shared major versions suggest type experiments are reasonable. They do not establish hydration or peer compatibility.

## Functional adaptation

| Source | Binding and state | Required behavior in our shell |
|---|---|---|
| S093 | Controlled local radio selection with draft and committed values | Explicit Apply, failure distinct from empty, escape restores focus |
| S094, S096 | Client range callbacks and page route via authenticated gateway | Keyboard equivalent to text gestures, phone sheet, cancellation token per page, unavailable fallback |
| S097–099 | Only S098 safe status vocabulary via current job polling | Announce transitions, retry authorized reads only. No raw errors, admin actions or binary URLs |
| S100–102, S112 | Retain shell and notes API. Adapt only selected-ID state scoped to session | Loading, empty, stale revision and failure separate. Cancel late requests and restore trigger focus |
| S103 | Pure validated filter to typed practice query | Reset pagination on filter change. Unknown scope rejected server-side |
| S090, S119, S121 | Retain receipt polling and current backend | Reconnect by receipt, preserve pending work, no alternate chat store |

Use existing white-and-red semantic tokens in light and dark themes. Rebuild spacing and component hierarchy locally. Translate Tailwind 3 utilities into local v4 patterns without importing upstream globals, plugins or content config. Bound client components to interactive controls. Keep selection APIs out of server rendering. Exercise strict-mode remount, back navigation, keyboard-only input, zoom and narrow layouts. Compare compressed route chunks, hydration time and input latency on identical fixtures before and after. Reject unreviewed initial-route growth. Lazy-load separately approved optional enhancements.

## Minimal adoption policy

| Dependency family | Disposition | Decision experiment after approval |
|---|---|---|
| Existing Python 3.12, FastAPI, Pydantic, pypdf, FSRS, web stack | Already available | Preserve locks and run typed local fixtures. Upstream Python range >=3.11 and <3.15 alone proves no package compatibility |
| Python standard library math, normalization and collections, browser range APIs | Compatible but optional | Verify rank vectors, Unicode round trips and keyboard fallback |
| Upstream React components, CSS and custom hooks | Requires adaptation | Isolate pure behavior, replace client bindings, measure SSR and bundle delta |
| PDF.js via pdfjs-dist 6.2.108 upstream | Requires explicit installation approval | Only if text previews inadequate. Verify worker CSP, same-origin access, bounded memory, revoke URLs and disable active content |
| KaTeX 0.16.27 upstream | Requires explicit installation approval | Plain formula text first. Test trust disabled, bounded expansion, safe output and screen reader reading order |
| PyMuPDF and third-party parser assets | Additional licensing review | [Publisher licensing](https://pymupdf.readthedocs.io/en/latest/about.html) lists AGPL/commercial paths. No adoption without rights and parser isolation review |
| Framer Motion 12.24.11 upstream, animation runtimes | Excessive for current scope | Prefer CSS, static and reduced motion. Require performance evidence before reconsideration |
| BM25 package | Requires explicit installation approval | Compare deterministic offline retrieval under 04 before proposing runtime dependency |
| FAISS, LlamaIndex, graph engines, PageIndex, embedding and reranking stacks | Excessive for current scope | See [retrieval criteria](04_RETRIEVAL_EVALUATION_ARCHITECTURE.md). Require isolation, withdrawal and operating-cost evidence |
| Upstream environment, external skill runners and arbitrary parser execution | Rejected | Keep existing bounded extraction and provider boundary |

Every new package also requires direct and transitive rights, maintenance, security, resource and lock review. No installation recommended for the first offline slice.
