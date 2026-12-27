# 09 · Unified study workspace

| Existing behavior | Adapt within current contract | Requires approval for new semantics |
|---|---|---|
| StudyLibrary accepts text, text PDF, DOCX and PPTX up to 2 MiB | Show accepted, processing, failed, duplicate and ready outcomes. Read extracted pages | Original-layout renderer, OCR and persistent anchors |
| TutorWorkspace lists conversations and opens document/page links | Preserve quote, source name, return focus and private history | Exact selection tutoring and note-revision sources |
| NotesWorkspace protects generated sections and saves learner edits | Explicit save, conflict reload, export and source availability | Persistent linked annotations |
| VisualWorkspace supports step text, annotations and saved visuals | Board first, temporary annotation warning | Cross-session linked board notes |
| Existing card generation and review | Send supported sources through validated drafts, require learner acceptance, return to topic revision | Any additional source type or derived mastery claim |

Desktop uses material list, reading column and one contextual pane. Collapse list before losing readable width. At phone sizes use one panel with Back to page. Retain page and source identity through authorized navigation. Recheck on return. The [question contract](../../apps/api/classroom/tutor_contracts.py) has question and document references only. Do not advertise selected-text grounding via concatenation.

## Additive anchor contract for owner review

1. Derive actor from authenticated session. Require exact set equality for owned ready sources. Store immutable extraction generation and page digest internally. Existing UUID5 over extraction version, page and offset cannot distinguish every content replacement.
2. Confirm document, generation, one-based page, half-open Unicode scalar range and bounded exact quote. Convert browser UTF-16 offsets. Reject broken graphemes and unsupported bounds. Preserve math exactly. For layout variation map normalized cluster boundaries back to original text. Multiple matches require explicit reselection. Never choose the first occurrence.
3. Bind anchors and note revisions to command fingerprint. Check ownership, generation, readiness, conversation, current epoch where applicable and lease before calling provider and inside serialized publication. Supply bounded excerpts as untrusted data. Reject unknown passage IDs. Rebuild citation text server-side. Unsupported evidence yields clarification or abstention.
4. Serialize source withdrawal against publication. Invalidate dependent jobs and unavailable links, cancel playback, clear cached excerpts and block stale preview on read. Preserve independently authored text under existing policy. No old-worker recreation. Verify independent sessions on SQLite and PostgreSQL, including deletion after inference and replacement at the same offset.

Keep page-level linking until this passes. Follow [grounding details](../phase-5a2/06_DOCUMENT_GROUNDING_AND_CITATION_INTEGRATION.md).
