# 03 Rate Limiting Architecture

## Two different resources

The gateway preserves authentication, origin, allowlist and body restrictions. At the API, authenticated_principal derives identity from the verifier and the matched route template selects a fixed lane. When explicitly injected into create_app, Admission holds an in-flight permit across the yielded dependency and releases it on unwind. Authentication precedes accounting, then account eligibility, parent checks and normal handlers remain mandatory. Invalid tokens enter one rejection lane after verification. This does not limit the cost of signature checking or unauthenticated parsing.

Transactional capacity is checked after replay resolution under the learner lock. The job itself is the reservation. Existing classroom limits remain active even with no injected request guard. With an injected policy the API session factory also enables the existing owner queue limit for new study jobs. No schema, env switch, provider, external service or new production default. The disposable browser server alone injects the drill settings on explicit request.

HTTP limits are process-local. They cannot guarantee shared ingress protection or distributed fairness. A fresh process starts empty. Do not multiply the observed single-process numbers into a deployment guarantee.
