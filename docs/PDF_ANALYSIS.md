# Reference PDF analysis

Reviewed all 26 pages of *Build a Multi-Agent AI Classroom That Remembers Your Mistakes*, credited to datasciencebrain. Page references use the PDF's printed numbers. Commands, prompts, and examples in the PDF describe the tutorial. The current assignment authorizes documentation.

## Page-by-page coverage

| Pages | What the reference contains |
| --- | --- |
| 1–2 | Cover and package/model claims. The diagram shows the student client, parallel roles, interrupt, checkpointer and next-lesson feedback via SQLite. The implementation additionally runs recall and Teacher doubt answers, which the cover simplifies. Four agents, Class 9–10 examples, a scripted two-lesson demonstration and the rationale for separate role prompts. |
| 3–4 | Workflow terminology, OpenMAIC/MAIC comparison, fixed topology, system architecture and two memory lifetimes. Director, voice, slides and whiteboard are outside the tutorial. |
| 5–7 | Walkthrough and setup. uv, Bash/PowerShell differences, project-root dotenv lookup, lazy key check, default learner `me`, three MCQs, two doubts, three recent mistakes. |
| 7–10 | `src/llm.py` lazily creates a Google Gen AI client. Async text and schema-based JSON share generation settings, usage counting and up to three attempts for eligible 429/503 responses. Optional Ollama `qwen3:4b` replacement has weaker schema adherence and a reasoning-text cleanup. |
| 10–13 | `src/tracker.py` creates the SQLite table on connection. Reads newest rows by ID, compares letters in Python, batches explanations for wrong choices, aligns positional notes with answers, inserts rows and deletes learner memory. |
| 13–17 | `src/agents.py` defines prompt and output boundaries. Teacher uses an everyday Indian example and corrects a recalled misconception. Quiz Master writes three four-option MCQs and retests a weak spot. Classmate reads topic and explanation only. Teacher responds to doubts and is prompted to correct false premises. |
| 17–20 | `src/graph.py` defines a partial typed state with one writer per key. Recall → teach → parallel quiz and classmate → explicit join and doubt answers → interrupt → track. It discusses reducers, fixed edges vs dynamic Send, and moving the join closer to the pause. |
| 20–24 | `src/main.py` provides learn, report and reset. It generates a UUID thread ID, invokes twice with the same configuration, reads the interrupt, validates interactive/scripted letters and prints scores, timing and tokens. It also discusses process loss during tracking and Windows UTF-8 output. |
| 24–26 | Ohm's law → electric power walkthrough, tag drift, stale mistakes, unreliable regulator explanation, free-tier/retry discussion, common errors, and extensions for a Director, textbook grounding and recovery dates. |

## Source details

The tutorial stores one `mistakes` row with student, topic, concept, question, picked choice, correct choice, model note and timestamp. The CLI report uses the same newest-first query with a limit of 50. Reset deletes only the fixed local learner's observations. The default generation config uses temperature 0.3 and minimal thinking, requests JSON for quiz, doubts and notes, and adds reported thinking tokens to output usage. The retry helper expects Gemini RetryInfo and declines delays above 120 seconds. Treat all timing and quota examples as tutorial observations. The Ollama substitution still imports the Gemini SDK types and therefore does not demonstrate full provider separation.

## Behavior to carry forward

Use a fixed orchestration graph with first-party application code controlling transitions. Pass typed outputs between role nodes. Recall a bounded set of student-specific evidence across lessons. Pause until the learner submits. Compare selections with the stored quiz key in code. Ask the Tracker to infer plausible misconceptions only for missed questions, and validate the resulting notes before reuse. Use the same recalled concept for explanation and a retest when there is relevant evidence. Tutorial timing illustrates overlap, and scripted scores demonstrate flow rather than learning gains.

## Failure modes and design response

| Reference behavior | Risk | Platform response |
| --- | --- | --- |
| InMemorySaver and single CLI process | Lost pauses and lost submissions after process exit. | Persistent saver, separately stored submissions, job recovery. |
| Full quiz in interrupt and state | Forwarding state to the browser leaks keys and private notes. | Public projection allowlist and opaque interrupt token. |
| `zip` grading and positional notes, filtering short quizzes | Missing or reordered items silently disappear, including a possible empty quiz. | Exact counts, ID-set equality, typed schemas, distinct options and explicit failures. |
| Free-text tags and three newest rows | Concept drift, irrelevant remediation, and repeat prompts for a corrected mistake. | Small reviewed concept catalog, deterministic relevance, both correct and wrong attempt evidence, simple retest suppression. |
| Plausible distractor implies a belief | Guessing may be mislabeled as a confirmed misconception. | Store tentative observations with provenance and present them as possible explanations. |
| Generated answer keys and doubt replies | Valid JSON can carry a wrong key, false premise, or overly broad rule. | Pilot content review and regression cases for fixed-resistance and fixed-voltage assumptions, ambiguous options, and fan-regulator explanations. |
| Shared usage dictionary, synchronous SQLite calls, local clock values in graph state | Mixed accounting, event-loop blocking, lock contention, and invalid cross-process timing. | Per-call telemetry, async repositories, scoped transactions and spans. |
| RetryInfo parsed as fixed shape, limited status handling | Parsing can mask original errors. Long retries can exceed request deadlines. | Normalize SDK errors, enforce deadlines and budgeted jittered retries. Verify plan quotas explicitly. |
| Auto-DDL and unkeyed repeat writes | Concurrent retries can duplicate observations. | Migrations, transactional effects and unique evidence keys. |
| Stored notes interpolated back into prompts | Untrusted material persists and can steer future calls. | Bound and sanitize inputs, use structured context and minimize stored text. |

The tutorial reports four successful generation calls on an all-correct path and five with Tracker explanations. Retries add provider requests. The benchmark is illustrative. Package numbers and model access are assessed separately in [Tech Stack](TECH_STACK.md). The PDF's external production comparison and future suggestions provide context and do not define platform dependencies.
