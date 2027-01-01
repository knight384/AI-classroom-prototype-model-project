# Learning continuity

The mock exam clock, adjustments, accepted answers, deterministic scoring and final result remain authoritative in A/storage/mock_exams.py. No session action changes deadlines, submissions, job receipts, memory or assessment keys.

The proxy now covers /exams and descendants. When a save or deadline read returns 401, W/components/workspace/mock-exams.tsx invalidates the local view. The workspace provides a fixed same-account sign-in link and a clock warning. W/lib/auth-policy.ts permits exactly /exams/mock in addition to the existing constrained lesson ID. Sign in, select Resume exam or View exam results and load server history. Another learner sees only their own history. A rejected or unsent answer is not saved. Do not queue blind writes on sign-in. Time spent signed out is counted.

Test an interrupted attempt, compare original and restored deadline and question projection, submit once, clear session and compare persisted score on re-entry. Preserve the adjusted-time rollback and lost-acknowledgement cases. An empty cookie jar simulates lost browser access, not a timed provider expiry. Test background expiration, device sleep and assistive navigation separately. Offline local drafts are not promised.
