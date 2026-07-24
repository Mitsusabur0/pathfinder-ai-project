# Rules Arbiter — Task Tracker / Backlog

> Status: Draft for approval  
> Last updated: 2026-07-24  
> Target: Five focused implementation days, approximately 30–40 hours  
> Hard gate: **Do not start Phase 1 until the user explicitly approves all four documentation files.**

## How to use this tracker

- Work phases in order unless a task is explicitly marked parallel-safe.
- Keep at most one major implementation phase active.
- Mark an item complete only when its stated behavior is implemented and verified.
- Add links to tests, reports, commits, or artifacts beside completed high-risk items.
- Record architecture or product changes in [DECISION_LOG.md](./DECISION_LOG.md).
- If scope must be cut, move work to the post-v1 backlog rather than silently deleting it.
- At the end of each session, update the handoff section at the bottom of this file.

## Phase 0 — Documentation and approval

Goal: establish an agreed product and technical contract before implementation.

- [x] Align on v1 goal: interview-ready vertical slice.
- [x] Align on target users: live-session GM and rules-curious reader.
- [x] Align on the three semantic outcomes.
- [x] Align on core versus nice-to-have features.
- [x] Align on Remaster-only rules.
- [x] Align on official SRD-only evidence.
- [x] Align on technology stack and bounded workflow.
- [x] Align on performance, scale, security, privacy, cost, and quality targets.
- [x] Align on five-day timeline and API-centered demo.
- [x] Verify the current Archives of Nethys official-rules-archive status.
- [x] Verify current OpenAI, LangGraph, Chroma, E5, FastAPI, and database guidance.
- [x] Draft [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md).
- [x] Draft [TECHNICAL_SPEC.md](./TECHNICAL_SPEC.md).
- [x] Draft this backlog.
- [x] Draft [DECISION_LOG.md](./DECISION_LOG.md).
- [ ] User reviews all four documents.
- [ ] Resolve any requested documentation changes.
- [ ] User explicitly approves the complete documentation set.
- [ ] Record approval date and any amendments in the decision log.

Exit gate:

- [ ] Documentation is explicitly approved.
- [ ] No unresolved product or architecture question blocks Phase 1.

## Phase 1 / Day 1 — Foundation, contracts, and containers

Estimated effort: 6–8 hours

Goal: create a typed, testable, containerized service skeleton with no fake claim that the AI workflow is already complete.

### Repository and quality foundation

- [ ] Initialize Git after documentation approval.
- [ ] Add a Python `.gitignore` and editor-independent line-ending policy.
- [ ] Create `pyproject.toml` for Python 3.12.
- [ ] Select compatible dependency versions and commit a lock file.
- [ ] Configure Ruff formatting/linting.
- [ ] Configure the selected static type checker.
- [ ] Configure pytest markers, including an opt-in `live` marker.
- [ ] Add a single local quality command that runs formatting check, lint, typing, and deterministic tests.

### Licensing and provenance foundation

- [ ] Confirm the current ORC and Paizo policy requirements before adding any rules text.
- [ ] Choose and document the software-code license separately from rules-data licensing.
- [ ] Add required attribution/notice placeholders.
- [ ] Add a release checklist that blocks publishing incomplete legal notices.
- [ ] Ensure the public description says the application is unofficial and not Paizo-endorsed.

### Application skeleton

- [ ] Create the package boundaries described in the technical spec.
- [ ] Add typed settings with safe defaults and environment validation.
- [ ] Add `.env.example` with placeholders only.
- [ ] Add request-ID middleware.
- [ ] Add structured JSON logging and redaction helpers.
- [ ] Implement RFC 9457-style Problem Details models.
- [ ] Implement `/health/live`.
- [ ] Implement `/health/ready` with placeholder dependency checks that fail honestly.
- [ ] Define public request/response Pydantic schemas and discriminated unions.
- [ ] Add OpenAPI descriptions for the three outcomes and error contract.

### Relational persistence

- [ ] Define SQLAlchemy models for corpus, source, chunk, ingestion, audit, retrieval, and feedback records.
- [ ] Initialize Alembic.
- [ ] Create and manually review the initial migration.
- [ ] Enable SQLite foreign keys, WAL, and a documented busy timeout.
- [ ] Add one-session-per-request dependency handling.
- [ ] Test migration upgrade on an empty temporary database.
- [ ] Add migration drift checking.

### Docker Compose foundation

- [ ] Create a non-root Python 3.12 application image.
- [ ] Add locked dependency installation and efficient Docker layer ordering.
- [ ] Add `migrate`, `chroma`, `api`, and one-shot/profile `ingest` services.
- [ ] Keep Chroma internal to the Compose network.
- [ ] Add persistent named volumes.
- [ ] Add health checks and health-based startup ordering.
- [ ] Verify no secret is baked into an image or committed.

### Day 1 verification

- [ ] Deterministic tests pass locally.
- [ ] Static checks pass.
- [ ] Docker images build.
- [ ] Compose starts Chroma and the API.
- [ ] Liveness is healthy.
- [ ] Readiness correctly reports that no active corpus exists.

Exit gate:

- [ ] Typed API and database contracts exist.
- [ ] Reproducible container environment works.
- [ ] No rules content has been added without completed provenance checks.

## Phase 2 / Day 2 — Corpus, ETL, embeddings, and retrieval

Estimated effort: 7–8 hours

Goal: build and promote a small, legally reviewed, versioned rules corpus and retrieve traceable evidence from it.

### Corpus design

- [ ] Create the source-manifest schema.
- [ ] Pin Player Core source ID 216 and GM Core source ID 218.
- [ ] Create the exact encounter-and-spell coverage map.
- [ ] Select approximately 25–40 Player Core spells, including edge-interaction candidates.
- [ ] Verify every selected entry is Remastered and from an allowlisted source.
- [ ] Reject entries labeled `Legacy Content`.
- [ ] Record source URL, record type/ID, printed page, errata label, capture timestamp, and hashes.
- [ ] Prepare a very small licensed fixture corpus for deterministic tests.

### Extract and transform

- [ ] Implement offline snapshot loading; do not add live runtime crawling.
- [ ] Implement allowlist, host, source-ID, and checksum validation.
- [ ] Extract mechanical text and provenance while excluding navigation, art, lore, and instructions.
- [ ] Normalize Unicode and whitespace without paraphrasing rules.
- [ ] Implement document-level deduplication.
- [ ] Implement heading-aware chunking.
- [ ] Enforce the E5 token ceiling and 300–400-token target.
- [ ] Generate deterministic document, chunk, and vector IDs.
- [ ] Unit-test normalization, splitting, IDs, and rejection paths.

### Embeddings and vector loading

- [ ] Pin an exact `intfloat/multilingual-e5-small` model revision.
- [ ] Configure `passage: ` for documents.
- [ ] Configure `query: ` for queries.
- [ ] Enable normalized embeddings.
- [ ] Assert 384-dimensional vectors.
- [ ] Create Chroma collections with explicit cosine space.
- [ ] Add complete scalar provenance metadata.
- [ ] Pre-cache the embedding model for the demo environment.

### Versioned promotion

- [ ] Implement `building`, `validated`, `active`, `retired`, and `failed` states.
- [ ] Build a new Chroma collection per corpus/index version.
- [ ] Store canonical normalized source and chunk text in SQLite.
- [ ] Validate manifest, row, vector, dimension, count, and hash consistency.
- [ ] Add known-entry retrieval smoke checks.
- [ ] Atomically promote only a fully validated corpus.
- [ ] Preserve the previous active corpus on failure.
- [ ] Make an identical manifest hash an auditable no-op.
- [ ] Test failed promotion and rollback behavior.

### Retrieval

- [ ] Implement active-corpus lookup.
- [ ] Implement filtered top-k vector retrieval, initially k=8.
- [ ] Resolve every Chroma result through canonical SQLite provenance.
- [ ] Reject stale or mismatched vector records.
- [ ] Deduplicate results.
- [ ] Assign response-local source IDs.
- [ ] Record rank and raw distance without calling it confidence.
- [ ] Add retrieval unit and integration tests.

### Day 2 verification

- [ ] One-shot ingestion succeeds from a reviewed fixture/snapshot.
- [ ] Re-running identical ingestion is idempotent.
- [ ] Known queries retrieve expected sections.
- [ ] A failed new corpus does not replace the active corpus.
- [ ] `/v1/corpus` reports exact active coverage and versions.
- [ ] Readiness becomes healthy only when the retrieval contract matches.

Exit gate:

- [ ] A traceable, versioned corpus is active.
- [ ] Retrieval works without any OpenAI call.
- [ ] Every result can be mapped back to exact canonical source text.

## Phase 3 / Day 3 — Bounded workflow and OpenAI generation

Estimated effort: 7–8 hours

Goal: implement the three response outcomes with strict evidence and citation boundaries.

### Domain and session behavior

- [ ] Implement the internal evidence-decision schema.
- [ ] Implement public Rules Answer schema.
- [ ] Implement public Clarification Needed schema.
- [ ] Implement public Ruling Request schema.
- [ ] Add invariant tests ensuring exactly one result payload.
- [ ] Implement `ConversationStore` interface.
- [ ] Implement six-turn, 30-minute in-memory TTL store.
- [ ] Test expiry, turn bounding, and cross-session isolation.

### Model gateway

- [ ] Add role-specific model configuration.
- [ ] Set cost-balanced default to `gpt-5.6-terra`.
- [ ] Configure the Responses API and native JSON-schema Structured Outputs.
- [ ] Configure low reasoning as the initial latency/cost baseline.
- [ ] Set `store=False`.
- [ ] Set output-token and timeout limits.
- [ ] Disable multiplicative provider/library retries.
- [ ] Implement a request-wide retry/call budget.
- [ ] Capture token and model metadata.
- [ ] Add replaceable fake evidence and answer models for tests.

### Prompts

- [ ] Version the evidence-assessment prompt.
- [ ] Version the response-generation prompt.
- [ ] Treat retrieved passages as untrusted quoted data.
- [ ] State the “no explicit resolution found in the indexed evidence” boundary.
- [ ] Prohibit claims from model memory.
- [ ] Permit only supplied response-local source IDs.
- [ ] Separate official adjacent rules from generated ruling options.
- [ ] Include stopping and retry conditions.
- [ ] Add prompt-focused adversarial fixtures.

### LangGraph workflow

- [ ] Define typed graph state.
- [ ] Implement validation/scope node.
- [ ] Implement ephemeral-context node.
- [ ] Implement retrieval node.
- [ ] Implement evidence-assessment node.
- [ ] Implement one-rewrite conditional edge.
- [ ] Implement Rules Answer generation.
- [ ] Implement Clarification Needed generation.
- [ ] Implement Ruling Request generation.
- [ ] Implement deterministic output/citation validation.
- [ ] Implement one bounded citation-repair path.
- [ ] Implement safe terminal errors when budgets are exhausted.
- [ ] Compile without persistent graph-state checkpointing.
- [ ] Test the maximum rewrite, repair, and model-call counts.

### Citation enforcement

- [ ] Ensure the model outputs source IDs only.
- [ ] Verify IDs belong to the request’s retrieved set.
- [ ] Require citations for material official-rules claims.
- [ ] Construct URLs, headings, pages, versions, hashes, and excerpts from SQLite.
- [ ] Verify excerpts are exact stored text.
- [ ] Withhold invalid output from the API.
- [ ] Test invented IDs, URLs, excerpts, and orphaned citations.

### API integration

- [ ] Implement `POST /v1/questions`.
- [ ] Implement supported-scope detection and typed 422 response.
- [ ] Connect conversation IDs and TTL state.
- [ ] Return corpus, usage, and timing metadata.
- [ ] Map provider, retrieval, validation, and timeout failures to typed errors.
- [ ] Add API examples for all three outcomes.

### Day 3 verification

- [ ] Direct answer case returns exact canonical citations.
- [ ] Missing-fact case asks one focused clarification.
- [ ] Create Water-style edge case produces a neutral Ruling Request.
- [ ] No response claims universal rules silence from retrieval alone.
- [ ] Invalid citations never cross the API boundary.
- [ ] Paid live smoke test is opt-in and budgeted.

Exit gate:

- [ ] All three semantic outcomes work end to end with fakes.
- [ ] At least one explicitly authorized live-provider smoke case works.
- [ ] Model and retry behavior is demonstrably bounded.

## Phase 4 / Day 4 — Evaluation, security, audit, and observability

Estimated effort: 7–8 hours

Goal: measure the system and test its failure modes instead of relying on a good-looking demo.

### Audit and feedback

- [ ] Persist privacy-safe request audit metadata.
- [ ] Persist retrieval ranks/distances and cited flags.
- [ ] Do not persist raw question/answer content by default.
- [ ] Implement `POST /v1/feedback` with bounded reason codes.
- [ ] Implement local/debug-only trace endpoint.
- [ ] Test trace authorization in exposed mode.

### Observability

- [ ] Add stage timing instrumentation.
- [ ] Log model, prompt, corpus, embedding, and chunker versions.
- [ ] Log token counts, retry counts, and sanitized errors.
- [ ] Verify raw questions, answers, excerpts, and secrets are redacted.
- [ ] Add readiness checks for schema, Chroma, corpus, and embedding-contract mismatch.

### Security controls

- [ ] Enforce request and body size limits.
- [ ] Add source-data prompt-injection defenses.
- [ ] Keep CORS deny-by-default.
- [ ] Add service API-key enforcement for non-local bind mode.
- [ ] Add a small in-memory rate limit for exposed demo mode or document the reverse-proxy enforcement point.
- [ ] Fail startup for unsafe exposed-mode configuration.
- [ ] Add tests for prompt injection, source injection, secret leakage, and session crossover.

### Golden dataset

- [ ] Author 12 direct-answer cases.
- [ ] Author 8 clarification cases.
- [ ] Author 10 Ruling Request cases.
- [ ] Author at least 3 adversarial cases.
- [ ] Author at least 3 unsupported-scope cases.
- [ ] Label expected source sections and acceptable alternatives.
- [ ] Label required/prohibited claims and reason codes.
- [ ] Split development and held-out subsets.
- [ ] Human-review all labels.

### Local evaluation runner

- [ ] Load and validate golden-set schema.
- [ ] Calculate hit@1 and hit@5.
- [ ] Calculate expected-source recall.
- [ ] Calculate semantic outcome accuracy.
- [ ] Calculate unsupported-scope accuracy.
- [ ] Calculate citation validity and claim coverage.
- [ ] Count fabricated citations and rules-gap false answers.
- [ ] Record schema/validation failures.
- [ ] Record latency, model calls, retries, and token usage.
- [ ] Estimate cost from a dated configurable price snapshot.
- [ ] Generate machine-readable and Markdown reports.
- [ ] Add CI-friendly exit codes for acceptance gates.

### Performance harness

- [ ] Add 200-operation warm retrieval benchmark.
- [ ] Add 10-client API load test with fake model providers.
- [ ] Capture machine and configuration details.
- [ ] Keep cold-start and warm latency separate.

### Day 4 verification

- [ ] Deterministic test suite passes.
- [ ] Security/adversarial tests pass.
- [ ] Golden data validates.
- [ ] Evaluation runner produces a complete baseline report.
- [ ] Local load harness produces p50/p95/p99 and error counts.

Exit gate:

- [ ] Quality and security are measurable.
- [ ] No acceptance claim relies on “it looks right.”
- [ ] Audit behavior matches the privacy contract.

## Phase 5 / Day 5 — Tuning, acceptance report, and interview demo

Estimated effort: 5–8 hours

Goal: tune only from evidence, freeze a reproducible v1, and prepare a concise technical demonstration.

### Retrieval and workflow tuning

- [ ] Run the development retrieval set.
- [ ] Tune chunk policy and top-k one variable at a time.
- [ ] Add a distance guard only if evaluation demonstrates a reliable benefit.
- [ ] Rebuild a new version after retrieval-contract changes.
- [ ] Re-run held-out retrieval evaluation.
- [ ] Tune prompts only for measured failure modes.
- [ ] Assign new prompt versions after changes.
- [ ] Re-run the full deterministic suite after each tuning decision.

### Live model evaluation

- [ ] Confirm API budget before starting.
- [ ] Run the golden set with the cost-balanced default.
- [ ] Record actual model, reasoning, tokens, latency, and errors.
- [ ] Compare `gpt-5.6-sol` on a small representative subset only if budget permits.
- [ ] Keep the stronger model only where a measured quality gain justifies cost/latency.
- [ ] Complete human faithfulness/usefulness review.

### Acceptance report

- [ ] Report hit@5 against the 90% target.
- [ ] Report outcome accuracy against the 90% target.
- [ ] Verify 100% citation-ID validity.
- [ ] Verify zero fabricated citations.
- [ ] Verify zero labeled edge cases asserted as official rules.
- [ ] Report unsupported-scope behavior.
- [ ] Report retrieval and end-to-end latency honestly.
- [ ] Report token usage and estimated cost.
- [ ] List any missed target and the next experiment; do not hide it.

### Demo and handoff

- [ ] Write a concise README from the approved docs.
- [ ] Add setup, configuration, ingestion, evaluation, and test commands.
- [ ] Add license/provenance notices and the unofficial-project statement.
- [ ] Prepare a deterministic Rules Answer demo case.
- [ ] Prepare a deterministic Clarification Needed demo case.
- [ ] Prepare the Create Water-style Ruling Request demo case.
- [ ] Prepare retrieval/audit trace examples.
- [ ] Prepare corpus/status and evaluation-report examples.
- [ ] Rehearse a 5–7 minute API-centered walkthrough.
- [ ] Prepare a short architecture and tradeoff explanation.
- [ ] Test the complete demo from a clean clone/environment.
- [ ] Tag or record the exact demo version.

### Final v1 gate

- [ ] All PRD acceptance criteria pass or misses are explicitly documented.
- [ ] All deterministic tests and quality checks pass.
- [ ] Docker Compose demo works from documented commands.
- [ ] No secret or unlicensed/unattributed content is present.
- [ ] Documentation and decision log match implemented behavior.
- [ ] Nice-to-have work has not displaced a required acceptance item.

## Post-v1 backlog — Start only after the final v1 gate

### User experience

- [ ] Minimal chat UI
- [ ] Response detail control
- [ ] Streaming
- [ ] Exportable/printable Ruling Request

### Language

- [ ] Spanish-query golden set
- [ ] Cross-language retrieval evaluation
- [ ] Spanish responses with English source citations

### Corpus

- [ ] Additional Remaster rulebooks
- [ ] Formal source-update workflow
- [ ] Selectable Legacy corpus with strict isolation
- [ ] Official errata as separately labeled evidence, if policy changes

### Platform

- [ ] PostgreSQL adapter and migration test
- [ ] Redis conversation-store adapter
- [ ] Managed/secured vector-store evaluation
- [ ] OpenTelemetry and metrics
- [ ] Cloud deployment
- [ ] Kubernetes manifests
- [ ] Identity, roles, and multi-tenant access filters

### Content ingestion

- [ ] Permissioned automated source synchronization
- [ ] PDF ingestion
- [ ] OCR
- [ ] User-provided documents and access-control enforcement

## Definition of done

v1 is done only when:

- the approved PRD behavior is implemented;
- the three outcomes and unsupported-scope behavior are tested;
- exact citations are mechanically enforced;
- the active corpus is versioned and reproducible;
- ingestion is idempotent and failed promotion is safe;
- the golden-set thresholds pass or deviations are explicitly accepted;
- security/privacy tests pass;
- real performance and cost measurements are recorded;
- Docker setup works from clean instructions; and
- the project can be demonstrated and explained without relying on hidden manual steps.

## Session handoff

Update this block at the end of every project work session.

- **Current phase:** Phase 0 — awaiting documentation review and approval
- **Last completed item:** Cross-document consistency and link validation
- **Verification evidence:** Four Markdown documents present; all relative links resolve; fenced examples are balanced; no implementation files exist
- **Next task:** User review; implementation remains blocked
- **Blockers:** Explicit documentation approval
- **New decisions to log:** None pending at validation
