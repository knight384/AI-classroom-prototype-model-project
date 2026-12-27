# 10 · Admission and provenance review

## Source obligations

Classroom root LICENSE is MIT. DeepTutor root LICENSE and pyproject.toml identify Apache-2.0 with copyright 2025 Data Intelligence Lab, The University of Hong Kong. See [pinned license](https://github.com/HKUDS/DeepTutor/blob/37d9d984683e014a17c01751baf391dbe2933eec/LICENSE) and [Apache terms, sections 3–6](https://www.apache.org/licenses/LICENSE-2.0). Treat adapted upstream expression as separately attributed. Never replace its terms with a blanket local MIT label. Legal review remains open.

Before import, record repository, immutable SHA, file, symbol, original blob digest, author and copyright notices, per-file headers, dependencies, license identifiers, destination, changes, reviewer, approval and regression cases. Supply the Apache license to recipients, mark modified files prominently, preserve applicable copyright, patent, trademark and attribution notices and carry applicable NOTICE attribution in a permitted form if present. No tracked standalone NOTICE was found at this pin. Recheck when scope changes. Review patent conditions and avoid trademarks or implied endorsement.

[THIRD_PARTY_NOTICES.md](https://github.com/HKUDS/DeepTutor/blob/37d9d984683e014a17c01751baf391dbe2933eec/THIRD_PARTY_NOTICES.md) identifies CSSwitch, Hermes Agent and thinking-orbs under MIT. Check exact lineage before reusing related files and retain required notices. Upstream npm lock labels pdfjs-dist Apache-2.0 and Next, React, Tailwind, KaTeX, framer-motion and react-markdown MIT. Metadata is a discovery aid. Review bundled fonts, workers, vendored sources and transitive distributions separately. [PyMuPDF terms](https://pymupdf.readthedocs.io/en/latest/about.html) offer AGPL or commercial routes. Defer it for qualified review. No license inference for model weights, third-party skills, training data, books, artwork or voices. Follow [asset policy](../PHASE_5_ASSET_AND_LICENSING_POLICY.md).

## Threat boundaries for adaptation

| Source evidence | Required control and negative test |
|---|---|
| S022–024, S108 | Supabase principal from the gateway determines owner. Do not accept a workspace string or partner identity as authority. Test alternate owner ID, stale session and revoked document. |
| S024, S045, S106 | Upstream source resolution checks permission, PDF suffix and digest. Retain object references only. Test encoded traversal, absolute paths, symlink escape, changed files, oversized documents and stale thumbnails. |
| S035, S053–055 | Treat extracted text, labels, Markdown, selected text and profile metadata as untrusted. Keep instructions isolated. Test forged tool requests, malicious citations and attempts to alter grading. |
| S018–019, S025, S084–085, S105 | Do not import dynamic installation, executable generated code, external MCP connections or unchecked HTML. Reject active content, remote asset loads and unauthorized tools. Keep declarative visual validation. |
| S020–021, S086–087 | Keep secrets server-side. No client provider settings, arbitrary URLs, automatic hosted voice or logging of prompt bodies. Test redaction, cancellation and no network on unavailable local speech. |
| S029, S060–066, S106 | Propagate removal across active and prior indexes, annotated excerpts, summaries, queues, citations, cache and restored snapshots. Fence on current owner, lease, epoch and generation. Test withdrawal during publication and after restore. |
| S003, S009, S090 | Bind replay cursor to authorized turn. Recheck scope on reconnect. Never expose hidden reasoning, answer keys or another owner's trace. |
| S048–052 | Use only synthetic gold passages. Sanitize errors and segregate answer fallback from retrieval. Treat diagnostic exports as potentially sensitive. |

This is a design review. No exploit tests, production security certification, scanner, container rehearsal or independent legal determination was performed. Preserve [DV01–DV14](../DEFERRED_VERIFICATION_REGISTER.md).

S129 defines reference and owner/server storage helpers. Before any future provider evaluation independently verify encryption, rotation, redaction and access policy. A secret reference alone proves none of these protections.
