# Character speech integration architecture

[Workspace shell](../../apps/web/src/components/workspace/shell.tsx) owns session settings. [Voice controls](../../apps/web/src/components/workspace/voice-controls.tsx) render explicit local actions. The existing [provider](../../apps/web/src/lib/voice.ts) chooses one live handle for dictation or narration within the page. The document language selects compatible device voices. A visible string and typed options enter a native utterance only on activation. No backend payload, model call, new preference record or speech queue of prior text.

Presentation uses the current catalog identity. Stored turn attribution and canonical Teacher, Classmate, Quiz Master and Tracker behavior remain separate. Do not use audio as assessment evidence or alter citations, FSRS, authorization, checkpoint IDs or grading. One graph worker per database.
