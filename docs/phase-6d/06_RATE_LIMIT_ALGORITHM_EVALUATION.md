# 06 Rate Limit Algorithm Evaluation

| Candidate | Burst, cost and lifetime | Disposition |
|---|---|---|
| Fixed windows | Small state, double bursts at reset, needs common time | Avoid for rolling request boundary |
| Sliding event log | Exact recent attempts, constant append, amortized expiry, bounded by total per lane | Selected for local HTTP. Monotonic time, one short lock, no I/O inside |
| Token bucket | Smooth refill and flexible bursts, needs per-key storage, expiry and atomic clock handling | Reconsider for shared ingress after sizing |
| SQL receipt window | Shared and restart-safe, index and transaction cost, only accepted commands have receipts | Retain existing semantics, do not insert fake receipts |
| Active reservations | Bound simultaneous work independent of request frequency | Use scoped permits for handlers and durable job states for queued work |

The request log cannot distinguish intentional abuse from legitimate bursts. A full aggregate can deny another learner. Keep headroom, bound key count and test synchronized classes before rollout. Conservative cooldown hints can exceed time to first expiry.
