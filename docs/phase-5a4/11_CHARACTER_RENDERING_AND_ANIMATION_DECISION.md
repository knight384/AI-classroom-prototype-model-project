# 11 · Rendering decision

Start with existing role SVG and text, then original approved static portraits. Use local transparent WebP with reviewed PNG fallback where necessary. Require a versioned manifest with artist, origin, permission, allowed redistribution, modification rights, asset checksum and revocation path under [asset policy](../PHASE_5_ASSET_AND_LICENSING_POLICY.md). Remove unlicensed variants without losing the learner's work.

| Stage | Decision | Failure behavior |
|---|---|---|
| Still | Reserve 40px inline and 96px chooser frames. Lazy-load visible tiles and active portrait only | Name and canonical role remain, no broken frame |
| Expressions | Swap approved same-sized stills after decode. Retain only active and next bitmap per speaker | Keep neutral if unavailable. No score-linked emotions |
| CSS | Optional 120–160ms opacity or small transform on deliberate pointer interaction | Instant keyboard and reduced-motion transitions. No layout movement or blocking |
| Motion library or layered Canvas | No dedicated motion dependency required in current package. Canvas adds redraw and text-equivalent costs | Reopen only for measured unmet cue needs within 13 budgets |
| Live2D-style, VRM or Three.js | Defer. Require separate runtime and model rights, GPU, thermal and context-loss testing | Static presentation always available |

Idle → listening only after explicit start → pending on real command → speaking on actual audio start → paused, stopped or failed. One playback owner. Match session and utterance generation on every event. Stop on switch, navigation, source revocation and session change. Use [voice adapter](../../apps/web/src/lib/voice.ts). Confirm transcript before send. No silent cloud recognition. Amplitude is not phoneme timing. Only verified timed cues qualify for lip synchronization. Text-only skips media loads and retains all teaching controls. No video production.
