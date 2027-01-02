# 18 Upload Processing And Inference Admission Handoff

| Later phase | Admission input | Required settlement |
|---|---|---|
| 6E | Owner and command, declared bytes, actual streaming count, document count, owner storage and queue | Reject inconsistent length early, atomically commit verified bytes and job. Release incomplete reservation on failure or cancellation. Preserve withdrawal |
| 6F | Owned document generation, parser slots, time, expanded size and extraction concurrency | Fence parser completion, isolate scratch, reclaim after crash and reconcile cancellations before publication |
| 6G | Owner, global budget, policy version, model class, estimated units and retry allowance | Reserve before provider call, attach actual provider usage once, reconcile uncertain calls and expired work without double refunds |

Reuse 07 for request and job identity. Server-side estimates and measured bytes take precedence over claims. No malware engine, archive change, external service, new inference, metering table or cost enforcement in 6D.
