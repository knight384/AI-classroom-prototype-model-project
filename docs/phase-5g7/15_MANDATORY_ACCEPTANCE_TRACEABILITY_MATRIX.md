# T11 mandatory acceptance traceability

[Character tutor test plan](../PHASE_5_CHARACTER_TUTOR_TEST_PLAN.md) · [journeys](../PHASE_5_CHARACTER_TUTOR_USER_JOURNEYS.md) · [API tests](../../apps/api/tests/test_preferences.py) · [signed tests](../../apps/web/tests/integration/preferences.spec.ts)

T11 spans J1–J7. Evidence is composed across isolated learners and test layers. It is not a single uninterrupted live learner run. The table covers preference behavior on existing surfaces, without certifying every future journey feature.

| Requirement | Verification | Disposition |
|---|---|---|
| J1 defaults, choose, skip, reset, all seven | No-row read, loop over authorized originals, existing guide suite, mobile save and reload | Automated |
| New and returning learners | Synthetic first sign-in, another owner without settings, logout and return to saved A | Automated |
| T11 logout race | Hold committed response across logout in another tab. Check stale UI removal and hidden controls | Automated |
| T11 account isolation | A to B to A, scoped bearer mismatch, owner injection, absent auth, second browser profile | Automated |
| T11 invalidation | Remove catalog entries, disable pack, expire grant, verify fallback. Reject malformed and external keys | Backend simulation, no authorized external assets |
| T11 memory | Save during active practice, check selected answer, clear memory and confirm expired lesson stays unavailable | Automated |
| Concurrency | Concurrent identical saves, divergent revisions, 409, manual reload, clean-tab invalidation | Automated |
| Lost acknowledgement | Abort after real commit, retry same key, reject older revision | Automated, no host power-loss claim |
| Migration | Both databases, downgrade to 0023 and return, metadata boundary | Automated, production recovery open |
| J2 document source and attribution | Signed study-library and note scenarios plus independent profile route continuity | Existing source withdrawal and history checks, no live model claim |
| J3 visuals and tutor | Shared guide across visual and tutor routes, existing visual tests | Presentation continuity only |
| J4 lesson and assessment | Active answer remains, only preference POST, existing receipt, grades and Tracker checks | Automated |
| J5 cards and revision | Real gateway decks, due reviews, saved guide on flashcard route | Automated for existing surfaces |
| J6 exams | Independent context, disabled speech capability, restored paused guide, timer and concealed answers. Existing deadline and receipt tests | Automated, timing accommodation open |
| J7 speech and motion | Missing voice, unsupported synthesis, silent reload, synthetic start counters, text only, reduced motion, speech lifecycle | Browser simulation only |
| T09–10 | Empty portrait pack, existing renderer and speech coverage | Qualified artwork rights, physical hardware and actual cross-device handoff open |
| Release | Manual assistive technology, accessibility, performance, Phase 4 handback and all DV01–DV14 | Open |

No unattended acceptance of live identity, physical microphone, device voices, educational accuracy or production use.
