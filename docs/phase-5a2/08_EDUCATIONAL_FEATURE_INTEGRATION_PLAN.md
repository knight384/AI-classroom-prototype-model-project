# 08 · Educational surfaces and data boundaries

Core means an existing Phase 5 experience within the [roadmap](../PHASE_5_IMPLEMENTATION_ROADMAP.md). Plus means proposed expansion requiring separate approval, even when it fits a listed review window. No new endpoint, table or dependency is authorized here. Source numbers refer to [reviewed interfaces](01_FINAL_SOURCE_REUSE_CANDIDATE_MATRIX.md). Unless noted use current React, gateway and typed FastAPI reads only.

| Feature and review window | Current seam → proposed UI and upstream input | API, data and dependency boundary | Required negative or recovery check |
|---|---|---|---|
| Immersive reading · core library, plus reader after 5B | Page previews → focused reading pane with S096 navigation and S098 failure summary | Reuse owned page reads, session page cursor, text first. PDF renderer optional under 09 | Withdraw current page, clear pane and move focus to library |
| Selected explanation · plus after grounding | Document tutor → keyboard range confirmation using modified S078 and S094 callbacks | Add confirmed anchor to a separately versioned tutoring command under 06 | Duplicate phrase requires disambiguation. Injected directives stay inert |
| Interactive citation · core evidence, plus jump | Tutor citations → S045 owner resolver and S096 jump panel | Authorized excerpt read, generation required for exact jump, no paths | Changed edition never highlights a coincident offset |
| Annotations · plus after reader | Existing notes → S094 note action, S079 design only | New owner, revision, anchor and independent note reference. Require transactional unlink | Delete source during save, reject stale anchor and retain independent text |
| Personalized tutoring · core 5G | Existing question and documents → S093 profile selector around AgentPortrait | Session presentation under 07, unchanged turn storage. Generated style is plus | Switch mid-turn, identical evidence and no duplicate command |
| Socratic guidance · core scaffolding, plus generated hints | Teacher prompts → optional question steps. S090 state reference only | Local visible prompt before explicit submission, no hidden context | No unreleased exam answer appears in hints or narration |
| Mastery paths · plus after evidence review | Revision recommendations → S100 dashboard reference, S073 time model | Read existing attempts and due reviews. New path projection needs educational validation | Sparse or self-rated data cannot assert mastery |
| Inspectable memory · core review, plus evidence drill-down | Memory controls → evidence links inspired by S065 | Use owner-filtered current-epoch read projection. No prose-derived joins | Clear memory during read, discard stale response and preserve history |
| Learning notebook · core notes, plus linked capture | Note editing → adapt S102 selection, reference S083 and S112 | Keep note revision and existing receipts. New citations require 06 | Account switch and edit conflict cannot overwrite text |
| Question bank · plus after assessment audit | Practice and exam snapshots → adapt S103 filter for released practice only | Server allowlist, owner-scoped projection. Never index hidden solutions | Manipulated filters and active timed attempts reveal no keys |
| Multi-character discussion · core role display, plus new dialogues | Classroom turns → distinguish speakers via 07, S090 event reference | Existing ordered turns only. New exchanges need bounded server orchestration and cost approval | Reject impersonated roles and duplicate or out-of-order delivery |

## Memory and assessment invariants

A read projection can show the observed incorrect answer, separately labelled tentative interpretation, evidence date and authorized retest outcome. Link only by stored identifiers. Missing or withdrawn evidence yields unavailable detail. Recheck the current epoch on response and clear derived views on change. Preserve historical assessment receipts under existing retention rules. No additional learner profile store.

Only the current deterministic grader and adaptive retest workflow change assessment evidence. FSRS ratings continue to schedule reviews independently. No tutor, notebook, persona, inferred path or discussion writes mastery. Keep durable LangGraph checkpoints, source reconciliation and one graph worker per database. Interactive book generation and educational video stay deferred.
