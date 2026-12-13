# Disposable restoration drill

Close admissions, drain writes and confirm the sole worker has stopped. Snapshot business database, checkpoint store, private content and deletion ledger at the same boundary. Record schema revision, build digest, counts and checksums. Encrypt copies with a separately controlled key. Preserve the later withdrawal ledger outside the restored snapshot.

Restore into new isolated targets with provider egress disabled. Validate checksums, schema compatibility and counts. Apply withdrawals and memory epochs before starting a worker. Verify a paused quiz resumes once, accepted scores survive, cross-owner reads fail and stale leases cannot publish. Compare a post-snapshot deletion with the restored source and all its derivatives. Fail closed if reconciliation is incomplete. Roll back only to a compatible build, otherwise forward-fix the isolated copy.

Record snapshot age and time to verified service. Proposed drill targets for owner review are a 24-hour recovery point and four-hour recovery time. Both measurements remain open.
