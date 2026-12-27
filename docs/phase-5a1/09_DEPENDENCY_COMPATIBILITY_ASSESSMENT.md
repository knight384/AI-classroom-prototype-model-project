# 09 · Dependency compatibility

Compared upstream pyproject.toml, requirements/core.txt, requirements/modules/{server,knowledge,parsing,reading,renderer-manim,providers}.txt, requirements/rag-rerank.txt, Dockerfile and web/package*.json with [local Python manifest](../../apps/api/pyproject.toml), [web manifest](../../apps/web/package.json) and lockfiles. Declared ranges are not proof of resolution. Backend pins below refer to project requirements. Web versions use npm locks.

| Layer | DeepTutor | Classroom | Decision |
|---|---|---|---|
| Python | >=3.11 and <3.15 | >=3.12 and <3.13 | 3.12 intersects. Inspect isolated imports and syntax before porting. |
| Framework | FastAPI >=0.100.0, Pydantic >=2.0.0 | 0.165.0 and 2.14.4 | Nominally compatible. Dependency injection, validation and API contract tests still needed. |
| Persistence | Server extra includes PocketBase >=0.12 and Redis >=5,<7 | SQLAlchemy 2.1.9, PostgreSQL and SQLite, LangGraph 1.2.24 | Reject storage replacement. No new service for metrics. |
| Next and React | 16.4.5 and 19.2.3 | 16.4.6 and 19.3.0 | Similar APIs. Verify server/client boundaries, hooks and hydration. Do not downgrade. |
| TypeScript and Tailwind | 5.9.3 and 3.4.19 | 5.9.3 and 4.3.3 | Translate design tokens and utilities. Avoid wholesale CSS configuration imports. |
| PDFs | pypdf >=4, PyMuPDF >=1.26, pdfplumber, PDF.js 6.2.108 | pypdf 7.2.0 and extracted page views | Keep existing extraction. Review worker, WASM, fonts, CSP, bounds and licenses before rendered pages. |
| Markdown and math | react-markdown, remark-math, rehype-katex, KaTeX 0.16.27 | No matching KaTeX or react-markdown entry in current lock | Optional review only. Test hostile URLs, raw markup, complexity limits and accessible math. |
| Motion and renderers | framer-motion 12.24.11, optional Manim >=0.19 | No framer-motion entry. Original role portraits and validated scenes | Prefer existing CSS. Reject generated renderer execution. Character technology remains separately gated. |
| Retrieval | llama-index >=0.14.12, bm25s >=0.3.14,<0.4, FAISS CPU >=1.8,<2 on 3.12, NumPy and integration packages | Deterministic lexical retrieval | No framework for first benchmark. Model and binary dependencies need isolated evaluation. |
| Advanced extras | PageIndex >=0.2.10,<0.3, lightrag-hku 1.5.7, graphrag >=3.0.1,<4 for Python below 3.14, optional sentence-transformers >=3,<6 for below 3.14 | None required for proposed metrics | Defer graph, remote processing and Torch/model burden. |

## Footprint and deployment

Upstream npm lock contains 1,083 package records including the root versus 294 locally. These include development, optional and platform variants. The difference is not an estimated bundle delta. Upstream reading requirements include knowledge, parsing, mastery and notebook modules. Avoid importing that chain for selection matching. No root Python lock was identified upstream. Do not resolve dependencies during this checkpoint.

Windows verification later would require Python 3.12 wheels, Unicode file paths, bounded subprocess cleanup, concurrent index locks, memory and CPU limits. FAISS code uses serialized buffers for path portability. Test cold and warm loads rather than assuming parity. Upstream Dockerfile starts frontend dependency stages on Node 22.23.4. Keep the pinned classroom Node 24.15.0 and Python 3.12 builds. A browser worker changes static assets and policy. A native parser changes OS libraries, non-root permissions, memory, cache placement, image inventory and vulnerability review.

No dependency changes for isolated numeric routines. A reviewed adapter may use existing Pydantic. Every optional engine needs a separately approved lock diff, license and security review, benchmark, reproducible Windows/Linux checks and rollback. Do not run installation hooks or fetch models during research.
