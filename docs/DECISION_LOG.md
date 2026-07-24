# Rules Arbiter — Decision Log

> Status: Draft for approval  
> Last updated: 2026-07-24  
> Purpose: preserve the reasoning behind product and architecture choices so later sessions do not relitigate them without new evidence.

## Status definitions

- **Accepted** — explicitly agreed during alignment.
- **Proposed** — derived during technical research/specification and becomes accepted when the complete documentation set is approved.
- **Superseded** — replaced by a later decision; the original entry remains for history.
- **Rejected** — considered and deliberately not selected.

Implementation remains blocked until the documentation is approved. Approval should change the proposed decisions below to accepted, except for any item the user asks to revise.

## Decision index

| ID | Status | Decision |
|---|---|---|
| D-001 | Accepted | Optimize v1 for an interview-ready vertical slice |
| D-002 | Accepted | Target live-session GMs and rules-curious readers |
| D-003 | Accepted | Use three explicit semantic outcomes |
| D-004 | Accepted | Freeze a backend-first core and defer product extras |
| D-005 | Accepted | Use Remaster rules only |
| D-006 | Accepted | Allow only the official Pathfinder Second Edition SRD as evidence |
| D-007 | Accepted | Use Python, FastAPI, LangChain, OpenAI, E5, Chroma, SQLite, pytest, and Docker Compose |
| D-008 | Accepted | Use a bounded state workflow, not an autonomous agent |
| D-009 | Accepted | Target a small but measurable operating envelope |
| D-010 | Accepted | Adopt a local-first, production-minded security baseline |
| D-011 | Accepted | Define quantitative and human-reviewed v1 acceptance gates |
| D-012 | Accepted | Plan for five implementation days / 30–40 hours |
| D-013 | Accepted | Never equate a retrieval miss with universal rules silence |
| D-014 | Accepted | Keep conversational context ephemeral |
| D-015 | Accepted | Make OpenAI use configurable and cost-aware |
| D-016 | Accepted | Limit the initial corpus to encounter and spell adjudication |
| D-017 | Accepted | Use a reproducible API-centered interview demonstration |
| D-018 | Accepted | Require precise, inspectable citations |
| D-019 | Proposed | Operationally define the official SRD as an allowlisted AoN snapshot |
| D-020 | Proposed | Implement orchestration with the LangGraph Graph API |
| D-021 | Proposed | Run Chroma as a private service and keep SQLite canonical |
| D-022 | Proposed | Use one consistent synchronous online request path in v1 |
| D-023 | Proposed | Use OpenAI Responses plus Structured Outputs with a cost-balanced default |
| D-024 | Proposed | Keep evaluation repository-local |
| D-025 | Proposed | Build and atomically promote complete corpus versions |
| D-026 | Proposed | Let the model cite IDs only; construct citation metadata in code |
| D-027 | Proposed | Separate software and rules-data licensing and use an unofficial public identity |
| D-028 | Proposed | Keep v1 English-only; evaluate Spanish after core completion |
| D-029 | Proposed | Treat clearly unsupported coverage as an API problem, not a rules gap |
| D-030 | Proposed | Use reviewed offline source snapshots; no v1 live crawler |

## Decisions

### D-001 — Optimize v1 for an interview-ready vertical slice

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** The project exists primarily to build deep, demonstrable understanding for an AI developer interview. A complete Pathfinder consumer product is much larger than the available window.

**Decision:** Build a narrow end-to-end system that demonstrates ingestion, RAG, APIs, orchestration, evaluation, security, tests, observability, and containers. Prefer engineering depth over comprehensive rules coverage or visual polish.

**Alternatives considered:**

- Broad player-ready application
- Minimal question-and-answer proof of concept

**Consequences:**

- The project has a firm five-day core.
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

**Context:** UI, accounts, uploads, OCR, cloud deployment, and broad content could consume the schedule without improving the main interview evidence.

**Decision:** Core includes versioned ingestion, cited retrieval, three outcomes, bounded follow-up context, feedback/audit, evaluation, FastAPI, tests, and Docker. UI, Spanish support, uploads/OCR, accounts, streaming, Kubernetes, cloud, and automated source sync are post-core.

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

**Decision:** v1 indexes only Remastered material and rejects entries labeled Legacy. Selectable Legacy support is deferred.

**Alternatives considered:**

- Required Legacy/Remaster selector
- Mixed corpus with conflict explanations

**Consequences:**

- Every document and chunk carries a rules-era field.
- Remaster filtering is enforced during ingestion, not left to the prompt.

### D-006 — Allow only the official Pathfinder Second Edition SRD as evidence

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Community interpretations would blur the distinction between official rules and opinion.

**Decision:** Forums, Reddit, videos, wikis, and community rulings cannot establish a Rules Answer. v1 evidence comes only from the official rules archive within the declared allowlist.

**Alternatives considered:**

- Secondary community evidence
- Broad public-web ingestion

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
- `intfloat/multilingual-e5-small`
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
- up to approximately 10,000 chunks;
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

**Decision:** Allowlist sources, reject arbitrary uploads, treat retrieved text as untrusted, validate all schemas, keep secrets in environment configuration, omit raw content from normal logs, disable durable full-content retention by default, and require service authentication/rate limits outside localhost.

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
- passing deterministic tests; and
- recorded human faithfulness/usefulness review.

**Alternatives considered:**

- Qualitative demo only
- Hundreds of cases and fully model-graded evaluation

**Consequences:**

- Golden data creation is a first-class task.
- Results, including missed targets, must be reported honestly.

### D-012 — Plan for five implementation days / 30–40 hours

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** The project needs a time box that prevents feature drift.

**Decision:** Use five phases after documentation approval:

1. Foundation and Docker
2. ETL, embeddings, and retrieval
3. Workflow, OpenAI, and citations
4. Tests, evaluation, security, and observability
5. Tuning, report, and demo

**Alternatives considered:**

- Three-day reduced MVP
- Two-week product build

**Consequences:**

- The corpus is deliberately limited.
- Optional work is cut before core verification.

### D-013 — Never equate a retrieval miss with universal rules silence

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** Vector retrieval is fallible. “I did not retrieve it” is not equivalent to “it does not exist.”

**Decision:** Use the narrower statement, “I found no explicit resolution in the indexed SRD evidence.” Always expose the corpus version and coverage.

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

**Status:** Accepted  
**Date:** 2026-07-24

**Context:** The complete SRD is too broad to validate in five days.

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

**Decision:** A citation contains a local ID, source work/version, exact heading, canonical locator, short supporting excerpt, and content hash. Material rules claims reference citation IDs.

**Alternatives considered:**

- Overall page links only
- Excerpts without external locators

**Consequences:**

- Citation identity is part of ingestion and the API schema.
- Citation correctness can be evaluated mechanically.

### D-019 — Operationally define the official SRD as an allowlisted AoN snapshot

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** The ORC license does not require a discrete SRD download. Current official references point to Archives of Nethys. A joint Paizo–AoN statement dated today says AoN remains an official rules archive.

**Decision:** Define v1’s source as a versioned allowlist of Remastered AoN entries from Player Core source ID 216 and GM Core source ID 218.

**Alternatives considered:**

- Treat all AoN content as the corpus
- Build directly from whole rulebook PDFs

**Consequences:**

- “Official source” does not mean “all site content.”
- AoN HTML, art, and database design are not assumed to be licensed for copying.
- Snapshot metadata and hashes are mandatory.

### D-020 — Implement orchestration with the LangGraph Graph API

**Status:** Proposed  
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

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** An embedded persistent client is easy but weakens the API/worker separation. Chroma should not become the provenance authority.

**Decision:** Run Chroma in Docker client/server mode, connect via `HttpClient`, and keep it unexposed on the default network. Store canonical source/chunk text and identity in SQLite.

**Alternatives considered:**

- Embedded `PersistentClient`
- PostgreSQL/pgvector

**Consequences:**

- API and ingestion share a real service boundary.
- The vector index is rebuildable.
- Public deployment requires a stronger vector-store security design.

### D-022 — Use one consistent synchronous online request path in v1

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** Mixing sync Chroma, local CPU embeddings, async OpenAI, and database sessions adds failure modes that do not help the small target workload.

**Decision:** Use synchronous FastAPI path operations, synchronous LangGraph invocation, and one SQLAlchemy session per request/thread. Revisit async only after profiling or scale changes.

**Alternatives considered:**

- Fully async path
- Mixed sync/async adapters

**Consequences:**

- The implementation is simpler to explain and test.
- The 10-user envelope must still be load-tested.

### D-023 — Use OpenAI Responses plus Structured Outputs with a cost-balanced default

**Status:** Proposed  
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

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** The benchmark must remain reproducible. OpenAI’s current evaluation guide says its hosted Evals platform is scheduled to become read-only on 2026-10-31 and shut down on 2026-11-30.

**Decision:** Store golden cases in the repository and implement metrics/reporting locally with Python and pytest-compatible exit gates.

**Alternatives considered:**

- Hosted OpenAI Evals platform
- Manual spreadsheet-only evaluation
- LangSmith as a required platform

**Consequences:**

- No external evaluation service is required.
- Optional platform integrations can be added later without owning the source dataset.

### D-025 — Build and atomically promote complete corpus versions

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** Incremental cross-store updates can leave SQLite and Chroma inconsistent. The v1 corpus is small enough for complete rebuilds.

**Decision:** Build a new SQLite corpus version and Chroma collection, validate both, then atomically switch the active corpus pointer. Never rebuild the live collection in place.

**Alternatives considered:**

- Mutate active vectors incrementally
- Delete old content before loading new content

**Consequences:**

- Failed ingestion cannot break the current corpus.
- Storage temporarily contains multiple versions.
- Rollback is simple and explicit.

### D-026 — Let the model cite IDs only; construct citation metadata in code

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** Prompt instructions cannot guarantee that generated URLs, titles, pages, or excerpts are real.

**Decision:** Provide response-local IDs with retrieved evidence. The model references those IDs. Deterministic application code verifies them and builds every canonical citation field from SQLite.

**Alternatives considered:**

- Ask the model to produce full citation objects
- Post-hoc URL validation only

**Consequences:**

- Fabricated canonical citation metadata becomes mechanically preventable.
- Invalid references trigger one repair and then a safe error.

### D-027 — Separate software and rules-data licensing and use an unofficial public identity

**Status:** Proposed  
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

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** Spanish-over-English retrieval is a valuable interview extension, but the accepted scope classifies it as a nice-to-have.

**Decision:** v1 questions and answers are English. The multilingual embedding model keeps a low-cost path to later Spanish evaluation.

**Alternatives considered:**

- Spanish and English as equal v1 languages
- English-only model with no multilingual path

**Consequences:**

- The initial golden set has one language.
- Spanish support requires its own labeled retrieval and answer evaluation before being claimed.

### D-029 — Treat clearly unsupported coverage as an API problem, not a rules gap

**Status:** Proposed  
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

### D-030 — Use reviewed offline source snapshots; no v1 live crawler

**Status:** Proposed  
**Date:** 2026-07-24

**Context:** AoN provides a public rules archive but no assumed bulk-ingestion API or URL-stability contract. Runtime crawling creates availability, licensing, and data-poisoning concerns.

**Decision:** Build the corpus from manually reviewed offline snapshots referenced by an immutable manifest. Do not fetch rules at question time or implement a general crawler in v1.

**Alternatives considered:**

- Live page fetch per question
- Automated bulk crawl
- Whole-PDF OCR

**Consequences:**

- Corpus updates are deliberate rather than automatic.
- ETL remains demonstrable without coupling runtime availability to a third-party site.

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

