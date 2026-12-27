# 05 · Identity, teaching and role

## Selection trace

[Evidence](12_SOURCE_EVIDENCE_INDEX.md) S093 PersonaPicker keeps a search query and draft choice, resets on open from initialPersona and force-refreshes listPersonas via web/lib/personas-api.ts. A mounted guard discards late results. Its failure path sets an empty list, so an adaptation must separate network errors from an empty catalog. S054 exposes list, detail, create, update and delete operations. S053 PersonaService uses account path resolution, name validation, YAML front matter and PERSONA.md bodies. Presets include teacher, peer and research-assistant. A definition belongs to the account. Selection is also a session concern.

S088 carries a persona field. S055 around 202, 525 and 771 distinguishes an explicit selection or clear from an omitted value. A stored session preference and course defaults can participate. S006 around 686 calls load_visible_for_context. S053 looks for account content then administrator presets and can yield an empty style. The body is intended for system context. Safe YAML parsing does not make authored instructions trustworthy. Reject free-form prompt insertion and filesystem lookup from a learner-supplied name.

## Different kinds of identity

S056–057 partner_scope and PartnerManager involve user scope, partner configuration, session management and editable identity material. S061 provides a partner memory tool. S058–060 map membership to a live group turn, responder modes and shared whiteboard memory. PanelParallelMode fans out with asyncio.gather. Sequential and debate modes impose different ordering and can add calls. This whiteboard is shared discussion state. Our visual board is an authorized scene with separate access rules. Never merge their stores.

## Bounded proposal for 5G.1 and 5G.2

Resolve account and role server-side before applying a profile. Map an allowlisted versioned ID to a reviewed registry, presentation rhythm and optional neutral phrases. Explicit reset, absence and invalid selection must have distinct semantics. Preserve the existing role even if its portrait disappears. Session-first preferences, no new storage without review. Keep the canonical reply, evidence links and grade invariant. No raw persona strings, tool choices or permission flags in learner-controlled style fields.

| Original presenter | Presentation experiment | Invariant to test |
|---|---|---|
| Nera Vale | Terms, rule, units | Same equation and citations |
| Tavi Reed | Everyday analogy with a stated limit | No change to source facts |
| Oren Pike | Compare two supported strategies | No unapproved extra tool calls |
| Luma Crest | One hint at a time | Never disclose an exam key |
| Kit Fen | Optional prediction | No pressure or inferred mastery |
| Sera Holt | Time and submission cues | Server deadline unchanged |
| Ivo Dune | Observed evidence and pause | Tentative beliefs remain tentative |

Use [the existing role policy](../PHASE_5_CHARACTER_ARCHITECTURE.md). Reuse picker behavior selectively. Start Group Discussion with already-authorized contributions. Do not invent speakers, copy partner memories or launch more graph workers. Test reset, account switch, revoked pack, interruption and profile switch during a pending receipt. Keep [T01–T12](../PHASE_5_CHARACTER_TUTOR_TEST_PLAN.md) authoritative.
