# 15 Polling And Request Lifecycle

| Surface | Lifecycle and denial |
|---|---|
| Lesson and receipt | pollClassroom serializes reads, respects delay hints including 429 and 503, aborts wait on signal, stops after 30 iterations or 180 seconds. No grading resubmission from polling |
| Documents | One pending-list loop per mounted library pauses during mutation and stops on error. Abort and clear the timeout on disposal. The initial fetch is separate. Keep the 6A input-focus correction |
| Tutor and generated notes or visuals | Scope status to the selected parent, stop local observation on cancellation and re-read authoritative state. Never infer remote cancellation from a closed view |
| Cards | Existing delayed refresh uses current generation state. No automatic regeneration |
| Mock exams | Reopen server snapshots and reconcile receipt. UI clock is not a new deadline |

The browser regression exercises poll cancellation, stale navigation and account switching. No evidence justified shared private-response caching or cross-account coalescing. Separate tabs can still poll independently. Measure simultaneous tab activity before changing cadence. In-flight provider calls and disconnected clients may complete after UI disposal.
