# Sensitive asset inventory

Proposed classifications guide minimization. They are not an approved retention policy.

| Asset and source | Classification and permitted consumers | Lifecycle requirement |
|---|---|---|
| Session, recovery code, auth cookies (W/lib/supabase.ts) | Secret, browser cookie store and identity boundary only | Rotate, expire, clear, never include in traces |
| Provider, signing and database keys (A/config.py) | Secret, named runtime roles | Versioned secret injection, rotation and recovery drill |
| Learner ID, preferences (A/storage/catalog.py, preferences.py) | Private, owner and account service | Export minimally and erase on approved account closure |
| Mistakes, memory, plans and FSRS reviews (A/storage/memory.py, planning.py, card_reviews.py) | Restricted educational data | Separate retention of historical evidence from memory reset |
| Originals, previews, cited pages and derived notes, cards and visuals (A/storage/study_originals.py, notes.py, visuals.py) | Restricted, owner and authorized processing jobs | Propagate withdrawal, distinguish manual content, bound copies |
| Tutor context, responses and job payloads (A/tutor.py, A/storage/tutor_jobs.py) | Restricted, scoped worker and approved provider | Limit context and purge stale results and checkpoints |
| Hidden keys, exam snapshots and submission receipts (A/storage/assessment.py, mock_exams.py) | Integrity critical, grading service, limited owner projections | Preserve replay invariants and restricted archive access |
| Voice and artwork (W/components/workspace/voice-controls.tsx, portrait.tsx) | Sensitive input or rights-controlled media | Explicit consent, stop on exit, no unauthorized admission |
| Logs, dumps, CI evidence (A/http/main.py, infra/drill) | Restricted operations. Backups inherit highest included classification | Redact before export, independently manage encryption keys and deletion windows |
