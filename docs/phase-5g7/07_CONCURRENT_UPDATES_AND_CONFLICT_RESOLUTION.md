# Conflicts and interrupted saves

Apply updates only the local draft. Save submits the current snapshot against the last revision. Serialize under the owning learner lock. An exact replay of the latest accepted key and command returns the same revision. Older commands cannot overwrite a newer revision. This is latest-receipt recovery, not a permanent command archive.

A failed acknowledgement leaves Retry save available with the same key until edits change it. A 409 blocks saving. Reload saved preferences deliberately discards the draft and reads again. Reapply intended changes after checking the result. Reset is local until saved. A scoped BroadcastChannel carries a change hint only. Clean tabs reread, dirty tabs keep drafts and use server conflict detection. Independent devices synchronize on entry or manual reload. No background polling.
