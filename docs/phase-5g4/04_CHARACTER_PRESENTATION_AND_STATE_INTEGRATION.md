# 04 Character Presentation And State Integration

The state type comes from guides.generated.ts. The following are projections of actual view data, not new backend states.

| Visible event | Projection |
|---|---|
| Ready topic, lesson reading or preparation form | idle |
| Loading lesson, pending generation, saving rating or checking submission | pending |
| Open eligible worked example | explaining |
| Independent focus, practice confirmation or unrevealed recall | questioning |
| Discussion comparison, accepted result, planning, draft or review | reviewing |
| Interrupted lesson update or active timed attempt | paused |
| Failed lesson or unavailable revision totals | error |
| Expired lesson | unavailable |

Text-only is an independent display preference. No selected identity yields canonical labels only. Existing status elements still announce progress and errors. GuideLine is ordinary text to avoid echoing every status. No detection of attention, emotion, simulated thinking, playback or mastery. Switching during pending work does not rewrite historical attribution.
