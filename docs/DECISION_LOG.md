# Rules Arbiter — Decision Log

> Status: Approved<br>
> Last updated: 2026-07-28<br>
> Purpose: preserve the reasoning behind product and architecture choices so later sessions do not relitigate them without new evidence.
> Approval: the user explicitly approved the complete four-document set on 2026-07-28 with no amendments.

## Status definitions

- **Accepted** — explicitly agreed during alignment.
- **Proposed** — derived during technical research/specification and becomes accepted when the complete documentation set is approved.
- **Superseded** — replaced by a later decision; the original entry remains for history.
- **Rejected** — considered and deliberately not selected.

The documentation approval gate was cleared on 2026-07-28. All decisions that were Proposed at approval became Accepted; Superseded decisions retain their historical status.

## Decision index

| ID | Status | Decision |
|---|---|---|
| D-001 | Accepted | Optimize v1 for an interview-ready vertical slice |
| D-002 | Accepted | Target live-session GMs and rules-curious readers |
| D-003 | Accepted | Use three explicit semantic outcomes |
| D-004 | Accepted | Freeze a backend-first core and defer product extras |
| D-005 | Accepted | Use Remaster rules only |
| D-006 | Accepted | Allow only official published rules evidence |
| D-007 | Accepted | Use the agreed AI application stack; D-032 defines its preparation components |
| D-008 | Accepted | Use a bounded state workflow, not an autonomous agent |
| D-009 | Accepted | Target a small but measurable operating envelope |
| D-010 | Accepted | Adopt a local-first, production-minded security baseline |
| D-011 | Accepted | Define quantitative and human-reviewed v1 acceptance gates |
| D-012 | Superseded | Original five-day / 30–40-hour implementation plan |
| D-013 | Accepted | Never equate a retrieval miss with universal rules silence |
| D-014 | Accepted | Keep conversational context ephemeral |
| D-015 | Accepted | Make OpenAI use configurable and cost-aware |
| D-016 | Superseded | Limit the initial corpus to encounter and spell adjudication |
| D-017 | Accepted | Use a reproducible API-centered interview demonstration |
| D-018 | Accepted | Require precise, inspectable citations |
| D-019 | Superseded | Operationally define the official SRD as an allowlisted AoN snapshot |
| D-020 | Accepted | Implement orchestration with the LangGraph Graph API |
| D-021 | Accepted | Run Chroma as a private service and keep SQLite canonical |
| D-022 | Accepted | Use one consistent synchronous online request path in v1 |
| D-023 | Accepted | Use OpenAI Responses plus Structured Outputs with a cost-balanced default |
| D-024 | Accepted | Keep evaluation repository-local |
| D-025 | Superseded | Previous corpus-promotion proposal |
| D-026 | Accepted | Let the model cite IDs only; construct citation metadata in code |
| D-027 | Accepted | Separate software and rules-data licensing and use an unofficial public identity |
| D-028 | Accepted | Keep v1 English-only; evaluate Spanish after core completion |
| D-029 | Accepted | Treat clearly unsupported coverage as an API problem, not a rules gap |
| D-030 | Superseded | Previous source-acquisition proposal |
| D-031 | Accepted | Use the official GM Core PDF as the sole v1 data source |
| D-032 | Accepted | Use a local, layered, review-gated PDF-to-corpus pipeline |
| D-033 | Accepted | Rebaseline delivery from a measured corpus-preparation calibration |
| D-034 | Accepted | Pin the Phase 1 toolchain and defer Qwen3 from the CPU retrieval baseline |

## Decisions

### D-001 — Optimize v1 for an interview-ready vertical slice

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** The project exists primarily to build deep, demonstrable understanding for an AI developer interview. A complete Pathfinder consumer product is much larger than the available window.

**Decision:** Build a narrow end-to-end system that demonstrates data engineering, RAG, APIs, orchestration, evaluation, security, tests, observability, and containers. Prefer engineering depth over comprehensive rules coverage or visual polish. D-032 supplies the approved data-preparation implementation.

**Alternatives considered:**

- Broad player-ready application
- Minimal question-and-answer proof of concept

**Consequences:**

- The project has a bounded, calibration-gated core; D-033 now owns its schedule.
- Corpus breadth and UI polish are secondary.
- Production migration choices must still be explained even when not implemented.

### D-002 — Target live-session GMs and rules-curious readers

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** A live GM values speed and decisiveness; an independent reader values explanation and source discovery.

**Decision:** The primary user is a GM during or immediately after play. The secondary user is someone independently exploring Pathfinder rules. Players are not a separately optimized persona.

**Alternatives considered:**

- GMs and players as equal personas
- Between-session rules researchers only

**Consequences:**

- Responses lead with a concise conclusion and then evidence.
- Uncertain cases preserve GM authority.
- Performance targets reflect live-session use.

### D-003 — Use three explicit semantic outcomes

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** A binary answer/refusal contract cannot distinguish missing question facts from genuine rules ambiguity.

**Decision:** Every in-scope successful request returns exactly one:

1. Rules Answer
2. Clarification Needed
3. Ruling Request

A Ruling Request cites adjacent rules, explains the unresolved gap, and presents two or three neutral options with likely consequences. The assistant does not choose an option.

**Alternatives considered:**

- Answer or bare refusal
- AI-selected house-rule recommendation

**Consequences:**

- The response is a discriminated union.
- Outcome routing becomes an explicit evaluation target.
- Generated options require strong unofficial labeling.

### D-004 — Freeze a backend-first core and defer product extras

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** UI, accounts, uploads, cloud deployment, and broad content could consume the schedule without improving the main interview evidence.

**Decision:** Core includes cited retrieval, three outcomes, bounded follow-up context, feedback/audit, evaluation, FastAPI, tests, Docker, and the D-032 preparation pipeline. UI, Spanish support, uploads, accounts, streaming, Kubernetes, and cloud are post-core.

**Alternatives considered:**

- Minimal answer endpoint only
- Full consumer application from the start

**Consequences:**

- Nice-to-haves cannot begin until acceptance gates pass.
- FastAPI’s interactive documentation is sufficient for the required demo.

### D-005 — Use Remaster rules only

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Legacy and Remaster terminology/mechanics can conflict. Mixing them would undermine a strict assistant.

**Decision:** v1 answers only from Remastered material in the official GM Core source. Selectable Legacy support is deferred.

**Alternatives considered:**

- Required Legacy/Remaster selector
- Mixed corpus with conflict explanations

**Consequences:**

- D-032 preserves this boundary with a reviewed section/element allowlist and content/release roles.

### D-006 — Allow only official published rules evidence

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Community interpretations would blur the distinction between official rules and opinion.

**Decision:** Forums, Reddit, videos, wikis, and community rulings cannot establish a Rules Answer. v1 evidence comes only from the official published source declared by the active source decision; D-031 narrows that source to the official GM Core PDF.

**Alternatives considered:**

- Secondary community evidence
- Broad public-web evidence

**Consequences:**

- Ruling Requests may be less comprehensive but have a clean authority boundary.
- Source licensing and provenance become release gates.

### D-007 — Use the agreed AI application stack

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** The project should directly exercise the role’s priority technologies while remaining achievable.

**Decision:** Use:

- Python 3.12
- FastAPI and Pydantic
- LangChain ecosystem orchestration
- OpenAI generation
- a pinned local embedding selected on a selection split and accepted once on a sealed final split under D-032
- Chroma
- SQLite with SQLAlchemy/Alembic
- pytest
- Docker Compose
- structured JSON logging

**Alternatives considered:**

- PostgreSQL plus pgvector
- Direct OpenAI SDK with custom orchestration and no LangChain

**Consequences:**

- v1 demonstrates relational and vector stores separately.
- The production story includes PostgreSQL/Redis/secured vector infrastructure.

### D-008 — Use a bounded state workflow, not an autonomous agent

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** A strict rules product needs predictable routing, cost, and failure behavior.

**Decision:** Use explicit workflow stages with at most one retrieval rewrite and one citation repair. The model makes narrow evidence/routing decisions but cannot select arbitrary tools or loop indefinitely.

**Alternatives considered:**

- Fixed retrieve-then-answer chain
- General ReAct agent

**Consequences:**

- Each nondeterministic stage can be evaluated independently.
- The application owns all budgets and stop rules.

### D-009 — Target a small but measurable operating envelope

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** “Fast” and “scalable” are not meaningful without a workload.

**Decision:** Target:

- one local API instance;
- 10 concurrent active users;
- one pinned GM Core revision represented as reviewed logical elements and bounded retrieval units;
- warm retrieval p95 below 300 ms;
- non-streaming end-to-end p95 below 8 seconds under the documented live workload; and
- a 15-second provider timeout.

**Alternatives considered:**

- No formal targets
- Hundreds of users and high availability

**Consequences:**

- Local and provider benchmarks must be reported separately.
- Targets are not claims until measured.

### D-010 — Adopt a local-first, production-minded security baseline

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** The corpus is public, but questions, credentials, audit data, and model behavior still create risk.

**Decision:** Enforce the GM Core-only evidence boundary, treat retrieved text as untrusted, validate all schemas, keep secrets in environment configuration, omit raw content from normal logs, disable durable full-content retention by default, and require service authentication/rate limits outside localhost. D-032 adds source-hash, parser-sandbox, review-role, outbound-disclosure, and immutable-promotion controls.

**Alternatives considered:**

- Minimal demo security
- Full multi-tenant identity and encryption platform

**Consequences:**

- Security tests are core work.
- Public deployment is not equivalent to running the default local profile.

### D-011 — Define quantitative and human-reviewed v1 acceptance gates

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** A few impressive demo questions cannot establish RAG quality.

**Decision:** Use approximately 30–40 human-authored cases and require:

- 100% emitted citation-ID validity;
- at least 90% retrieval hit@5;
- at least 90% semantic outcome accuracy;
- zero fabricated citations;
- no labeled edge case asserted as official;
- development, selection, and sealed final-acceptance partitions with no tuning on final cases;
- passing deterministic tests; and
- recorded human faithfulness/usefulness review.

**Alternatives considered:**

- Qualitative demo only
- Hundreds of cases and fully model-graded evaluation

**Consequences:**

- Golden data creation is a first-class task.
- Results, including missed targets, must be reported honestly.

### D-012 — Original five-day / 30–40-hour implementation plan

**Status:** Superseded<br>
**Date:** 2026-07-24

**Context:** The project needs a time box that prevents feature drift.

**Decision:** Use five phases after documentation approval:

1. Foundation and Docker
2. Data-preparation decision, then retrieval implementation
3. Workflow, OpenAI, and citations
4. Tests, evaluation, security, and observability
5. Tuning, report, and demo

**Alternatives considered:**

- Three-day reduced MVP
- Two-week product build

**Consequences:**

- The corpus is deliberately limited.
- Optional work is cut before core verification.
- Actual-PDF forensics and the review burden invalidated this fixed estimate; D-033 replaces it while preserving the five-phase work breakdown.

### D-013 — Never equate a retrieval miss with universal rules silence

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Vector retrieval is fallible. “I did not retrieve it” is not equivalent to “it does not exist.”

**Decision:** Use the narrower statement, “I found no explicit resolution in the indexed GM Core evidence.” Always expose the corpus version and coverage.

**Alternatives considered:**

- Categorical “the rules are silent”
- Bare refusal without describing the gap

**Consequences:**

- Ruling Request language is part of the tested contract.
- Retrieval quality and corpus coverage remain visible caveats.

### D-014 — Keep conversational context ephemeral

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Follow-ups need context, but persistent chat history conflicts with the privacy baseline.

**Decision:** Keep at most six recent turns in memory with a 30-minute inactivity expiry. Persist only privacy-safe audit metadata. Redis is the multi-instance migration path.

**Alternatives considered:**

- Client-resubmitted history
- Complete conversations in SQLite

**Consequences:**

- Sessions do not survive restart.
- Horizontal scale requires a new session-store adapter.

### D-015 — Make OpenAI use configurable and cost-aware

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Routine development and repeated evaluation should not require the most expensive model.

**Decision:** Configure model IDs by role, use a cost-balanced default, keep deterministic tests provider-free, make live tests opt-in, record usage/cost, and plan within approximately US$10–20.

**Alternatives considered:**

- Always use the strongest model
- Add a local LLM runtime

**Consequences:**

- Model comparisons use the same golden cases.
- Cost is measured per successful task, not guessed from model names.

### D-016 — Limit the initial corpus to encounter and spell adjudication

**Status:** Superseded<br>
**Date:** 2026-07-24

**Context:** A broad multi-book rules corpus is too large to validate inside this project's bounded v1 schedule.

**Decision:** Cover general mechanics, action economy, checks/saves, movement/targeting/areas/line of effect, conditions, damage/healing/dying, spellcasting, relevant GM guidance, and approximately 25–40 selected spells.

**Alternatives considered:**

- Complete SRD
- Spells only

**Consequences:**

- Character catalogs, full equipment, classes/feats, subsystems, and bestiary coverage are excluded.
- Unsupported coverage must be explicit.

### D-017 — Use a reproducible API-centered interview demonstration

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** A purely free-form live LLM demo is fragile, while a code-only walkthrough is less persuasive.

**Decision:** Demonstrate one example of each outcome, the retrieval/audit trace, corpus metadata, and evaluation/latency/cost results through FastAPI docs or a small scripted client.

**Alternatives considered:**

- Polished chat UI
- Repository walkthrough only

**Consequences:**

- UI remains optional.
- Demo cases are versioned and rehearsed from a clean setup.

### D-018 — Require precise, inspectable citations

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** A document title or generic link is too slow to verify during play.

**Decision:** Material rules claims reference citation IDs, and every citation must precisely identify inspectable support from GM Core. D-032 defines the canonical source/snapshot IDs, verified breadcrumb, three page identities, geometry/character-or-cell locator, representation method, excerpt, and content hash.

**Alternatives considered:**

- Overall page links only
- Excerpts without external locators

**Consequences:**

- The API uses the canonical metadata contract defined by D-032 and detailed in the technical specification.
- Citation correctness can be evaluated mechanically.

### D-019 — Operationally define the official SRD as an allowlisted AoN snapshot

**Status:** Superseded<br>
**Date:** 2026-07-24

**Context:** This entry previously proposed Archives of Nethys as the operational source.

**Decision:** Superseded by D-031. Its operational details are intentionally withdrawn; GM Core is now the sole source and D-032 defines the approved preparation method.

**Consequences:** No source-selection or preparation mechanism from this decision remains active.

### D-020 — Implement orchestration with the LangGraph Graph API

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** The agreed bounded workflow needs visible state, conditional routing, and enforced loop counts.

**Decision:** Use typed LangGraph state, named nodes, and conditional edges. Use LangChain integrations inside nodes. Compile without a persistent checkpointer.

**Alternatives considered:**

- LangChain runnable chain only
- LangChain general agent
- Custom Python state machine with no LangGraph

**Consequences:**

- The project demonstrates current LangChain ecosystem orchestration.
- Ephemeral conversation state remains in a separate application interface.

### D-021 — Run Chroma as a private service and keep SQLite canonical

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** An embedded persistent client is easy but weakens the API/worker separation. Chroma should not become the provenance authority.

**Decision:** Run Chroma in Docker client/server mode, connect via `HttpClient`, and keep it unexposed on the default network. D-032 makes SQLite canonical and defines immutable, derived Chroma collections.

**Alternatives considered:**

- Embedded `PersistentClient`
- PostgreSQL/pgvector

**Consequences:**

- The API uses a real vector-service boundary.
- D-032 requires rebuilding Chroma from canonical SQLite units and atomically switching the active SQLite pointer.
- Public deployment requires a stronger vector-store security design.

### D-022 — Use one consistent synchronous online request path in v1

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** Mixing synchronous and asynchronous clients and database sessions adds failure modes that do not help the small target workload.

**Decision:** Use synchronous FastAPI path operations, synchronous LangGraph invocation, and one SQLAlchemy session per request/thread. Revisit async only after profiling or scale changes.

**Alternatives considered:**

- Fully async path
- Mixed sync/async adapters

**Consequences:**

- The implementation is simpler to explain and test.
- The 10-user envelope must still be load-tested.

### D-023 — Use OpenAI Responses plus Structured Outputs with a cost-balanced default

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** The response union and internal evidence decisions require dependable schemas. Current OpenAI guidance assigns GPT-5.6 Terra the balanced cost/quality role.

**Decision:** Use `ChatOpenAI` with the Responses API and native JSON-schema Structured Outputs. Default evidence and answer roles to `gpt-5.6-terra` at low reasoning. Keep `gpt-5.6-sol` as an optional limited comparison.

**Alternatives considered:**

- Chat Completions
- Sol for every request
- Luna as the untested default router

**Consequences:**

- Pydantic remains the application contract.
- Model defaults are dated and configurable, not permanent architecture.
- Luna is adopted only if evaluations show equivalent routing quality.

### D-024 — Keep evaluation repository-local

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** The benchmark must remain reproducible. OpenAI’s current evaluation guide says its hosted Evals platform is scheduled to become read-only on 2026-10-31 and shut down on 2026-11-30.

**Decision:** Keep the evaluation runner, schemas, and genuinely synthetic non-source fixtures in Git, and implement metrics/reporting locally with Python and pytest-compatible exit gates. Store the real-PDF golden questions, expected source IDs/passages, reviewer notes, and per-case outputs in an ignored private data directory. Version that private set with a manifest hash; only release-scanned aggregate reports may be committed.

**Alternatives considered:**

- Hosted OpenAI Evals platform
- Manual spreadsheet-only evaluation
- LangSmith as a required platform

**Consequences:**

- No external evaluation service is required.
- The public repository is reproducible for evaluator behavior without redistributing source-derived golden data.
- Real-corpus quality claims require the private manifest hash and cannot be reproduced from synthetic fixtures alone.
- Optional platform integrations can be added later without owning the source dataset.

### D-025 — Previous corpus-promotion proposal

**Status:** Superseded<br>
**Date:** 2026-07-24

**Context:** This entry previously proposed a specific cross-store build and promotion mechanism.

**Decision:** The proposal is withdrawn. D-032 replaces it with immutable staged snapshots, separate transactional `development`/`release` channel rows, request leases, and per-channel rollback.

**Consequences:** D-032 is the current proposed activation, promotion, and failure-recovery mechanism.

### D-026 — Let the model cite IDs only; construct citation metadata in code

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** Prompt instructions cannot guarantee that generated URLs, titles, pages, or excerpts are real.

**Decision:** Provide response-local IDs with retrieved evidence. The model references those IDs, and deterministic application code verifies them and constructs canonical citation metadata from trusted SQLite records. D-032 defines those fields and their provenance.

**Alternatives considered:**

- Ask the model to produce full citation objects
- Post-hoc URL validation only

**Consequences:**

- Fabricated canonical citation metadata becomes mechanically preventable.
- Invalid references trigger one repair and then a safe error.

### D-027 — Separate software and rules-data licensing and use an unofficial public identity

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** ORC-licensed rules mechanics, Paizo trademarks, and application code have different licensing concerns. An official source does not make the application official.

**Decision:** License code separately from the rules corpus, include all required notices/attribution, exclude Reserved Material, keep the project free if using the Community Use Policy, and present it publicly as:

> Rules Arbiter — an unofficial rules reference for Pathfinder Second Edition

The original “Pathfinder 2E Rules Arbiter” remains an internal concept name pending final trademark/policy review.

**Alternatives considered:**

- Use one license for code and rules content
- Describe the application as an official Pathfinder assistant

**Consequences:**

- Publishing rules data is blocked until notice review is complete.
- Public branding avoids implying Paizo endorsement.

### D-028 — Keep v1 English-only; evaluate Spanish after core completion

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** Spanish-over-English retrieval is a valuable interview extension, but the accepted scope classifies it as a nice-to-have.

**Decision:** v1 questions and answers are English. The data-preparation and retrieval design should evaluate multilingual requirements separately if Spanish is pursued later.

**Alternatives considered:**

- Spanish and English as equal v1 languages
- English-only model with no multilingual path

**Consequences:**

- The initial golden set has one language.
- Spanish support requires its own labeled retrieval and answer evaluation before being claimed.

### D-029 — Treat clearly unsupported coverage as an API problem, not a rules gap

**Status:** Accepted<br>
**Date:** 2026-07-24

**Context:** The corpus intentionally excludes character catalogs and many other rules. Treating every missing topic as a Ruling Request would confuse corpus incompleteness with genuine ambiguity.

**Decision:** Return a typed `unsupported_scope` Problem Details response when a question is clearly outside declared v1 coverage. Reserve Ruling Requests for in-scope interactions not explicitly resolved by indexed evidence.

**Alternatives considered:**

- Add a fourth semantic outcome
- Turn all misses into Ruling Requests
- Attempt an answer from model memory

**Consequences:**

- Scope classification requires tests.
- The three agreed successful outcomes remain unchanged.

### D-030 — Previous source-acquisition proposal

**Status:** Superseded<br>
**Date:** 2026-07-24

**Context:** This entry previously proposed an operational method for acquiring data from Archives of Nethys.

**Decision:** Superseded by D-031. Its implementation details are intentionally withdrawn; D-032 defines the proposed method for preparing the selected PDF.

**Consequences:** No source-acquisition or parsing approach from this decision remains active.

### D-031 — Use the official GM Core PDF as the sole v1 data source

**Status:** Accepted<br>
**Date:** 2026-07-28

**Context:** The user selected the official PDF edition of *Pathfinder Second Edition GM Core* in place of the previously planned Archives of Nethys source. It does not contain the broader Player Core rules and spell catalog assumed by the earlier scope.

**Decision:** Use the official local `Pathfinder 2e GM Core.pdf` as the sole v1 rules-data source. At the time of this decision, preparation was explicitly deferred; D-032 now supplies that proposed decision. Archives of Nethys, Player Core, other rulebooks, web pages, and model memory are not v1 answer evidence.

This decision supersedes D-016’s encounter-and-spell corpus, D-019’s Archives of Nethys source definition, and D-030’s source-acquisition proposal.

**Alternatives considered:**

- The previous allowlisted Archives of Nethys snapshot
- A combined Player Core and GM Core corpus
- Multiple official rulebook PDFs

**Consequences:**

- v1 coverage is limited to rules and guidance actually present in GM Core; unsupported Player Core questions must be reported as outside corpus coverage.
- D-032 documents the approved parsing/loading approach; implementation was authorized with the complete documentation set on 2026-07-28.
- The PDF and any derived content cannot be redistributed until Paizo terms, ORC obligations, attribution, and permissions have been reviewed.

### D-032 — Use a local, layered, review-gated PDF-to-corpus pipeline

**Status:** Accepted<br>
**Date:** 2026-07-28

**Context:** D-031 selected the source but deliberately left preparation unresolved. Inspection of the actual file found a strong 489-node outline but no link annotations or semantic tag tree. Every page has some native text, but three visible chapter-divider titles are absent from that layer, and the book uses repeated navigation rails, multiple columns, art-wrapped text, compound tables, stat blocks, duplicate glyphs, and in-page section transitions. Parser pilots showed that plain text loses structure and action tokens; Docling can normalize punctuation, leak furniture, misclassify list continuations, and miss compound tables; and the separate MuPDF comparison emitted U+0008 anomalies on four pages.

**Decision:** Prepare the exact, hash-pinned PDF through a one-shot local pipeline with these boundaries:

- `pypdf` independently records PDF metadata, page labels, outline/destinations, annotations, and safety-relevant catalog entries.
- `pdfplumber` supplies the canonical native characters, fonts, lines, rectangles, and page geometry.
- Docling supplies proposed reading order, element types, headings, lists, and table structures with OCR, VLM/picture description, remote services, and external plugins disabled.
- Every accepted Docling element maps back to native characters; disagreements are `review_required`, and corrections are explicit versioned overlays.
- The outline establishes coarse hierarchy after visible-heading reconciliation. Glossary/index definitions may be evidence; index pointers are reviewed aliases/edges, not categories or answer chunks.
- Elements receive both a retrieval role and a default-deny release classification. Only reviewed `evidence` enters retrieval, and only reviewed `licensed_material` may enter a released corpus or remote-model context. Reviewed `notice_only` text is permitted solely on mandatory legal/attribution surfaces and never as evidence.
- Chunking follows semantic paragraphs, lists, sidebars, stat blocks, glossary definitions, and table row groups. It never uses page-sized or blind fixed windows.
- SQLite is canonical and provides a pinned, safely serialized FTS5 BM25 path. Chroma stores precomputed dense vectors plus minimal scalar correlation/filter metadata—never document text—in an immutable per-snapshot collection. Every dense hit must rejoin the request's leased SQLite snapshot before deterministic, 1-based application-level RRF; an optional local reranker must earn its latency cost on the selection split.
- Embedding choice is closed without leakage: E5 is mandatory; Qwen3 joins the selection-split comparison only if Phase 1 admits it under measured hardware/time limits, otherwise its deferral is recorded. Freeze the qualifying candidate without opening acceptance data. Promotion follows only after retrieval, prompts, assessor/generation models, schemas, thresholds, retry/rewrites, and citation repair are frozen and the full stack passes one untouched acceptance run.
- A complete manifest versions the source, parser/model artifacts and options, corrections, schema, chunker, tokenizer, indexes, and retrieval constants. Corpus-only gates may atomically activate a private `development` channel. The frozen application contract is an immutable record attached to development; one immutable evaluation-run record and suite lease pin its exact tuple, golden-manifest hash, and code/lock hash across all sealed cases. The `release` channel copies only that passed tuple after legal/disclosure gates. Leases pin old tuples across concurrent pointer changes; retained snapshots/collections are deleted only after a grace period with no channel reference or live lease.
- The private working corpus remains local and ignored. The normal public artifact is source code plus synthetic fixtures and a bring-your-own-PDF command; a separately built ORC release corpus requires legal/policy review and complete notices.

**Alternatives considered:**

- Plain `pdftotext`, Markdown-only extraction, or page-sized chunks
- Trust the bookmarks, PDF object order, or Docling output without reconciliation
- Full-document OCR or VLM extraction as canonical evidence
- PyMuPDF as the production parser despite its AGPL/commercial licensing
- Dense-only retrieval or treating Chroma as the provenance authority
- Update the active SQLite/Chroma records in place
- Publish the private full-fidelity corpus under the software license

**Consequences:**

- Canonical citations can resolve to exact source characters, reviewed table cells, or a human-verified transcription with printed-page and geometry provenance.
- Exact terminology and semantic paraphrases both have retrieval paths, while a retrieval score still cannot be called confidence.
- The design adds parser reconciliation, correction/review tooling, a preparation image/profile, and extraction evaluation.
- The current 12–16-hour Phase 2 range is a risk-bearing planning input, not a validated promise; D-033 requires a timed calibration before bulk preparation.
- All meaningful included tables/diagrams and all anomalies require human review; automation cannot waive this gate.
- A parser, source, correction, chunking, or embedding change creates a new snapshot and full rebuild rather than mutating production state.
- Remote OpenAI use and public source-derived artifacts remain blocked until their release/disclosure classifications and current Paizo/ORC/terms obligations are reviewed.

### D-033 — Rebaseline delivery from a measured corpus-preparation calibration

**Status:** Accepted<br>
**Date:** 2026-07-28

**Context:** D-012's five-day / 30–40-hour target predated inspection of the actual PDF. The agreed design now includes three-parser reconciliation, review overlays, mechanically meaningful table/diagram review, anomaly fixtures, two retrieval paths, model-adapter measurements, immutable promotion, and an untouched acceptance set. Summed phase estimates already exceed the old target, while a precise full-book review rate has not yet been measured.

**Decision:** Supersede the fixed five-day promise. Use six to eight focused workdays and 43–56 hours as a provisional planning envelope, not a delivery guarantee. During Phase 1, run a 4–6-hour calibration on at least 20 stratified pages/regions covering every known layout/anomaly fixture, plus representative tables and stat blocks. Measure parser runtime, automatic reconciliation rate, human review minutes by layout class, table cells reviewed per hour, correction rate, peak memory, E5 throughput/query latency, and—only if it fits the machine—Qwen3 throughput/query latency.

Forecast the remaining work from the source inventory and the slower observed per-class rate, add a 25% contingency to preparation/review work, and record the hardware, sample, measurements, formula, and revised range. Before bulk Phase 2 preparation, explicitly approve either that rebaseline or a narrower v1 `evidence` allowlist. A time constraint may reduce coverage or defer Qwen/reranking, but it may not weaken provenance, material-accuracy, licensing, sealed-evaluation, or promotion gates.

**Alternatives considered:**

- Preserve 30–40 hours by assuming optimistic parser automation
- Commit immediately to a much larger estimate without a representative timing sample
- Lower table/anomaly review requirements to fit five days

**Consequences:**

- The five phases remain useful workstreams, but they no longer imply one phase per calendar day.
- The current phase estimates total 43–56 hours and must be replaced when measured evidence differs materially.
- E5 is the mandatory CPU baseline; Qwen3 and reranking are optional until hardware and selection-set results justify them.
- Full-GM-Core preparation remains the eventual goal. If a shorter v1 slice is chosen, excluded sections stay explicit and cannot be described as corpus-wide coverage.

### D-034 — Pin the Phase 1 toolchain and defer Qwen3 from the CPU retrieval baseline

**Status:** Accepted<br>
**Date:** 2026-07-28

**Context:** Phase 1 must turn dependency and embedding assumptions into reproducible measurements.
The approved design requires E5 as the CPU baseline and admits Qwen3 only when it fits the measured
memory/time envelope. The local host has 6 physical/12 logical CPU cores and 15.93 GiB RAM.

**Decision:** Use Python 3.12.13 and the exact dependency graph in `uv.lock`. Pin Chroma 1.5.9,
Docling 2.115.0, pypdf 6.14.2, pdfplumber 0.11.10, sentence-transformers 5.6.1, and the two model
revisions in `config/models.toml`. Keep `intfloat/multilingual-e5-small` as the Phase 2 CPU baseline.
Defer Qwen3 from Phase 2 indexing/retrieval because its measured CPU latency exceeds the approved
online and preparation envelope; it may return only on different hardware or a later measured gate.

The private 20-page calibration measured:

- Docling: 59.00 seconds warm and 2.45 GiB peak RSS, excluding OCR and remote/plugin/picture
  enrichment (the first cache-warming run took 79.21 seconds);
- E5: 94 units at 10.24 units/second, 17.14 ms median warm query latency, 384 dimensions, and
  1.56 GiB peak RSS; and
- Qwen3 0.6B: 32 units at 0.140 units/second, 794.47 ms median warm query latency, 1024 dimensions,
  and 1.62 GiB peak RSS.

Qwen3 fit memory but was about 73 times slower for sampled document throughput and 46 times slower
for the sampled warm query than E5. Its adapter nevertheless remains specified and tested by the
calibration command: instructed query, uninstructed document, left padding, last-token pooling, L2
normalization, and no silent truncation.

**Alternatives considered:**

- Admit Qwen3 because it fits memory, despite missing the latency/time envelope
- Omit the optional measurement and decide from published benchmark quality alone
- Reduce provenance or extraction review to recover the extra indexing time

**Consequences:**

- Phase 2 has one reproducible baseline rather than two expensive corpus builds.
- Qwen3 is not rejected on quality; the selection comparison is deferred because current hardware
  cannot satisfy the runtime gate.
- Human review timing, automatic reconciliation, correction rate, and the Phase 2 forecast remain
  pending. D-033's explicit rebaseline/coverage approval gate is not yet cleared.

## New decision template

Copy this section when a material choice changes product behavior, architecture, security, licensing, data, operations, or acceptance criteria.

```markdown
### D-XXX — Short decision title

**Status:** Proposed  
**Date:** YYYY-MM-DD

**Context:** Why a decision is needed.

**Decision:** What will be done.

**Alternatives considered:**

- Alternative A
- Alternative B

**Consequences:**

- Positive or enabling consequence
- Cost, limitation, or follow-up obligation
```
