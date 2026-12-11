# Platform architecture

The Next.js workspace sends learner operations through its same-origin gateway. The gateway checks allowed routes, write Origin, payload bounds and verified session before forwarding to the configured backend. FastAPI resolves learner ownership and runs storage commands. SQLite supports development. PostgreSQL supports business storage and separately initialized LangGraph checkpoints. Schema changes are managed by Alembic.

A learner owns lessons, memory, study materials, tutor conversations, notes, visual resources, decks and exam attempts. Decks contain typed cards. Review events refer to a particular card revision. Exam attempts retain a fixed question snapshot and saved answers. Owner-bound jobs use database leases, retry limits and publication checks. Run one graph worker per database. [Business schema](DATABASE.md) · [OpenAPI contract](../apps/api/openapi.json) · [Engine design](CLASSROOM_ENGINE_GUIDE.md)
