# 0toAI product reference

## Decision and evidence

Planning only, owner review required. Extend the existing study library and assessment evidence before considering a unified learner graph or practical labs. No change to current Phase 5 requirements, retrieval engine or delivery authorization.

Public inspection on 2026-12-31 (local workspace date). [0toAI homepage](https://0toai.app/) returned HTTP 200 via direct public GET after the search tool could not open it. Evidence is rendered text in the returned HTML, without signing in, saving a plan or running a lab.

| Observed public presentation | Limits |
|---|---|
| AI engineering course and resource listings, numbered progression, lab links and a starting progress indicator | Ten steps advertised. No verification of progress persistence, adaptive sequencing, subject switching, three difficulty levels or personalized daily schedules |
| Shelf, people directory heading, project discovery and system builder prompts | Site advertises 24 open projects and prepared blueprints. No repository, statistics, license, execution, expertise or completion checks |
| Graph section with zoom/fit controls, search section listing searchable attributes | Site advertises 273 free official resources. Counts, filtering behavior, graph semantics and access terms unverified |

Treat observations as product ideas. Do not copy the interface, catalog, source, branding or assets. Keep [Waifu Study Club](WAIFU_STUDY_CLUB_PRODUCT_REFERENCE.md) as a separate experience reference and DeepTutor as a read-only architectural reference.

## Comparison and proposed specifications

Current integration points include apps/api/classroom (auth, workflow, agents, storage, study_retrieval, notes, tutor and visuals) and apps/web/src/components/workspace. See the [learner guide](COMPLETE_APPLICATION_GUIDE.md). These are proposals for extending the following capabilities.

| Area and status | Existing evidence and proposed delta |
|---|---|
| A · Adaptive roadmaps · partial | Reviewed lessons, mistakes and exam goals exist. Add versioned prerequisite paths by subject, level, career or exam goal, daily availability and target date. Offer explainable next lessons based on verified outcomes and recent errors. Detect cycles and allow learner changes. |
| B · Personal graph · new | Existing source references and history supply edges. Connect subjects, chapters, concepts and prerequisites to documents, notes, maps, flows, cards, assessments, mistakes, due review and verified mastery. Expand a bounded neighborhood or equivalent list. A deliberate concept action opens a grounded question for the selected tutor. Never send on selection. |
| C · Bookshelf · enhancement | Extend the private Phase 5E reader and library with subject collections, authorized books, papers, technical manuals, tutorials, exam materials, uploaded notes and labeled AI resources. Add bookmarks, favorites, last page, recents, difficulty, estimated reading time and explainable related items. |
| D · Daily sessions · partial | Combine existing exam plans, FSRS due dates, deadlines and recent mistakes with available minutes, mastery evidence, difficulty, breaks and roadmap position. Offer editable 30/60/120/240 minute plans. Cap workload, handle overdue tasks and local day boundaries. |
| E · Learning collections · partial | Move beyond reviewed circuits only with curriculum approval. Reuse lesson, prerequisite, resource, practical assignment, assessment and revision templates for programming, AI/ML, data science, cybersecurity, mathematics, physics, computer science, engineering, cloud, DevOps, competitive exams and further approved subjects. |
| F · Unified search · new | Existing lexical document retrieval stays. Filter by owner and authorization before ranking lessons, uploads, notes, cards, maps, flowcharts, tutor history, released practice material and reference records. Exclude hidden keys. Recheck access before snippets and opening. Semantic or hybrid comparison needs the fixed E1–E3 benchmark, security, relevance, latency and cost evidence plus separate approval. |
| G · Practical lab · new, execution deferred | Begin with non-executable system diagrams, selectable components, dependencies, guided implementation milestones, checks and mistake review. Consider Python, web, REST, databases, ML, chatbots, RAG, multi-agent and architecture projects. Teacher explains, Classmate compares, Quiz Master checks, Tracker analyzes evidence. Characters personalize guidance only. Arbitrary execution is unsuitable without separate authorization and isolated CPU, memory, process, disk, network and wall-time limits. |
| H · Analytics · partial | Preserve deterministic results, FSRS and exam history. Show verified concept evidence, gaps, upcoming revision, corrections, assessment trends, labeled retention estimates, roadmap completion and exam coverage. Distinguish unknown evidence from low performance. No automatic mastery from self-ratings, inference or time spent. |

## Architecture and acceptance

Keep FastAPI as authority, Next.js behind the same-origin gateway and LangGraph responsible for durable lesson checkpoints. One graph worker per database. Preserve immutable assessment snapshots and receipts. Derive recommendations from versioned evidence. Use idempotent jobs and current owner, source and memory checks before generation and publication. Revocation must invalidate derived search results, edges and cached recommendations without destroying independent work. Require negative cross-account, interrupted resume, repeated command, stale publication and withdrawal tests.

Gate material intake on count, size, processing and decompression limits, quarantine and malware scanning. Treat uploaded instructions as data. Require session, authorization and deletion tests, private audit records, abuse monitoring, bot defenses, API limits and inference quotas. Review dependency provenance and restore drills. Track publisher, stable citation, license, permitted uses, attribution, expiry and withdrawal for each resource. Prefer links when redistribution is unverified.

Provide keyboard, screen-reader and reduced-motion paths, list alternatives to graphs, untimed alternatives where appropriate and responsive reflow. Paginate results, lazy-load visuals, cap traversal, meter storage and inference and measure cold/warm performance against approved budgets on constrained devices. Require accessible task completion, no unauthorized results, deterministic plan replay for fixed evidence, deadline and time-zone tests, independent curriculum review and explicit owner acceptance.

## Provisional sequence and dependencies

1. **6A** Authentication, cybersecurity and data protection first, including supply chain, recovery and audit safeguards.
2. **6B** Bounded secure ingestion after 6A. **6C** Cited point-wise summaries, enhanced automated notes, mind maps and flowcharts after withdrawal checks.
3. **6D** Authorized collections only after complete named-roster verification for approved anime seasons of Alya Sometimes Hides Her Feelings in Russian and Classroom of the Elite. Include students, supporting cast, council, faculty and other relevant named roles without a fixed cap. Require separate identity, adaptation, art and voice rights. No activation by default. This independent gate need not block unrelated study proposals.
4. **6E** Career tracks and learning paths need reviewed prerequisites. **6F** Bookshelf and search need scoped indexes. **6G** Personal graph requires stable IDs and deletion propagation from both.
5. **6H** Daily plans and analytics depend on trustworthy evidence. **6I** Guided practical labs require separate execution review. **6J** Integrated security, accessibility, performance and regression checks consolidate controls tested throughout.

This proposal does not supersede the [implementation roadmap](PHASE_5_IMPLEMENTATION_ROADMAP.md), [existing backlog](FUTURE_FEATURE_EXPANSION.md) or [deferred register](DEFERRED_VERIFICATION_REGISTER.md). Preserve deferred educational video and open podcast and OCR decisions. Owner decisions include phase numbering and priority, curriculum and mastery rubric, source licensing, retention, budgets, sandbox feasibility and reference research. No Phase 6 work authorized here. DV01–DV14 open. Production and real pilot NO-GO.
