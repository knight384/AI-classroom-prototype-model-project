# Character registry architecture

[Registry](../../apps/api/classroom/characters/registry.py) defines the closed catalog. [Presentation](../../apps/api/classroom/characters/presentation.py) maps a trusted role and state to accessible text or builds an isolated teaching preview. Neither module registers an endpoint, calls a model, reads a database or mutates a classroom.

The current G1 brief assigns the registry to the backend. This supersedes the TypeScript placement in [5A.4](../phase-5a4/04_CHARACTER_TUTOR_SYSTEM_ARCHITECTURE.md). Generate a typed consumer of metadata at the later integration boundary. Do not maintain a second editable roster. Classroom services have no dependency on this package.

The only approved pack is the bundled English text release 1.0. Its SHA-256 covers the projected catalog including role defaults. The regression fixture pins the reviewed value. This detects drift, it does not authenticate external packages. Missing and mismatched packs fall back to role text. Reject external manifests, role overrides, expiration fields with values and all fallback links at validation. Thus no cycle or expired grant can be loaded. No asset loader exists.
