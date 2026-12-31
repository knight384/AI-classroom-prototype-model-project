# 02 Classroom Character Integration Architecture

Use [existing character boundaries](../PHASE_5_CHARACTER_ARCHITECTURE.md). The path is generated catalog → validated GuidePicker → workspace GuideContext → GuideLine. No additional authority flows back. React renders the current name as text beside a short description of the visible task. Session reset removes that line. Canonical speakers remain on their own lines. A guide may present an old lesson without claiming authorship.

The private tutor continues to use its versioned, accepted guide snapshot and existing teaching approaches. No role prompts, graph nodes, browser storage, API fields, providers, checkpoints or database changes. The new component imports only the catalog type and consumes the existing context. Its props accept a registry state and text, never instructions or source identifiers.
