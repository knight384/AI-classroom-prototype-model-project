# 05 Trusted Ingress And Identity Keys

Verified UUIDs and fixed enum lanes are the only request keys. Anonymous denials share a single null key. The implementation never keys on address, email, subject hint, preference, character, route parameter, session selector, token text or forwarded chain. A valid token still needs active eligibility. The contract accepts matched templates only.

On loopback, Next forwards an allowlisted request with the verified session credential. Direct FastAPI requests have the same dependency. No trusted remote-address source is established here. For staging require a private API, explicit proxy allowlist and hop count, strip incoming Forwarded and X-Forwarded-* before injecting canonical metadata, validate the transport peer and reject ambiguous chains for network policy. Do not treat the gateway address as the whole classroom. Where identity is uncertain, apply a fixed anonymous aggregate bound rather than creating identities per header.

The local tests vary untrusted headers and keep one owner limit. Positive remote proxy provenance, IPv6 grouping, NAT and bypass-path verification require deployment evidence.
