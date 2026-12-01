# Educational evaluation

The synthetic reference set is in `apps/api/experiments/evaluate_classroom.py`. It uses the reviewed catalog's Electricity concepts and original examples based on the relationships and units in Chapter 11. [NCERT Class 10 Science, Electricity](https://www.ncert.nic.in/textbook/pdf/jesc111.pdf)

| Case | Expected result |
| --- | --- |
| Charge over time | 6 C over 3 s is 2 A using I = Q/t. |
| Work per unit charge | 12 J over 3 C is 4 V. |
| Resistance from voltage and current | 8 V divided by 2 A gives 4 Ω. |
| Ohmic resistor at constant temperature | 2 A through 3 Ω gives 6 V. |
| Electrical power | 6 V at 2 A gives 12 W. |
| Current consumption misconception | Current is unchanged across a resistor in a steady single-loop circuit. Energy is transferred. |
| Incorrect constant-resistance premise | Filament heating can change resistance. |
| Relevant current retest in electric power | 4 A for 5 s transfers 20 C. The question changes the unknown and scenario. |
| Irrelevant selection | The current observation is excluded from reflection of light. |

Run from `apps/api`.

```powershell
uv run --locked python -m experiments.evaluate_classroom
uv run --locked python -m experiments.evaluate_classroom --live --max-requests 8 --max-output-tokens 4096
```

Offline execution checks fixture keys through the deterministic scorer, catalog coverage and retest structure. It makes no model requests. The opt-in execution exercises the actual provider and four agents on a synthetic electric-power lesson with a current misconception. It reports configured and observed provider/model metadata, per-request latency and reported usage where present, plus synthetic review artifacts. The reviewer artifact intentionally includes synthetic quiz keys. Keep this tool outside learner-facing delivery.

The live command reserves each dispatch's maximum output tokens against a total budget before awaiting it. It counts corrective requests and disables transport and provider-level automatic retries for this run. Output allowance is a reservation, not actual token usage or a billing cap. Input and provider-reported thinking usage may be additional. A missing measurement remains missing. A failure produces a nonzero exit and any safely collected partial measurements.

## Human review rubric

Have a subject reviewer record Pass, Revise or Fail per row, list the exact artifact and cite the evidence supporting the decision. Treat a factual error, incorrect key or unsupported learner diagnosis as a release blocker. Record the model, configuration, run date and sampling scope for each reviewed run.

| Output | Evaluate |
| --- | --- |
| Teacher | Check factual and formula correctness, assumptions and units, conceptual clarity, grade-level fit, and remediation of the specific prior misconception. |
| Quiz | Verify structure, independent calculation of each key, one unambiguous correct option, plausible distractors, and concept alignment. |
| Classmate and teacher replies | Check that distinct doubts are relevant and useful, and that answers address the stated doubts accurately. |
| Tracker | Compare feedback with accepted evidence. Require a corrective explanation, explicit uncertainty, and no unsupported personal inference. |
| Retest | Independently verify the target, key, transfer from the original question, and structural novelty. Exclude unrelated memory and avoid treating one correct answer as mastery. |

Schema validation catches structural defects. Semantic and pedagogical quality require independent human judgment. The fixtures cover a small slice of one curriculum, model output can change between runs, and a successful live run does not by itself establish educational accuracy.
