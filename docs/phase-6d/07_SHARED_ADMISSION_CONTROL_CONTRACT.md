# 07 Shared Admission Control Contract

## Control contract

Policy local-v1 consumes one attempt per verified UUID and fixed operation class. Budget defines seconds, per-owner events, total events and concurrent handlers. reserve either enters a scoped permit, raises Refused with retry seconds or raises unavailable. Exceptions and cancellation release active capacity but do not refund an attempted request. No request dictates quantity or policy version.

The second boundary is durable. Under the learner lock, authorize the command and resolve its owner-scoped key and payload fingerprint. Return an existing receipt for identical work. Otherwise check capacity and insert one job in the same transaction. Queue and running states consume a unit. Terminal completion, withdrawal or authorized removal releases it. Reclaimed leases reuse the reservation. No second counter to settle.

Future typed dimensions need explicit server-estimated units, immutable policy version, subject, resource class, command scope, unique reservation, expiry, fenced transitions, actual usage and idempotent reconciliation. These fields are design only. Keep rate attempts, shared work and provider cost distinct.
