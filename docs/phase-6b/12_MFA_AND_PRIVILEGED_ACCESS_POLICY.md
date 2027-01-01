# Assurance contract · design only

No application administrator role or privileged login was introduced. Operations and tenant administration stay outside the learner API. An authenticated learner JWT or selected character never confers privilege.

For any future privileged action require independently granted operator role, verified session, recent approved factor and verified aal2 at the server. Reject missing or stale evidence and verifier failures. The synthetic truth table in tests/browser/session.spec.ts models prerequisites only. No enrollment, factor verification or administrative permission is implemented.

Propose provider TOTP with keyboard-accessible setup, textual alternative to QR, accessible error and recovery guidance, factor confirmation before removing an old device, recovery with independent identity checks, notification, credential rotation and audited emergency access. No help-desk bypass based solely on email. Keep learner choice open and check disability and shared-device implications. Evaluate passkeys separately after SDK and tenant capability review. Live enrollment, lost-device, downgrade and step-up testing require owner authorization.

The owner approved mandatory MFA before privileged live access and optional accessible MFA for learners. Privileged live access remains blocked. The proposed factor, enrollment, recovery and accessibility pathways require separate validation. No live enforcement or provider configuration is claimed.
