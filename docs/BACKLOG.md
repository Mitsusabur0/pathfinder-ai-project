# Rules Arbiter — Task Tracker / Backlog

> Status: Approved; Phase 1 in progress<br>
> Last updated: 2026-07-28<br>
> Provisional target: Six to eight focused workdays, approximately 43–56 hours<br>
> Approval gate: **Cleared by explicit user approval on 2026-07-28.**

> Planning note: D-033 supersedes the fixed five-day promise. Phase 1 includes a 4–6-hour representative timing/resource calibration; its measured rebaseline or a narrower explicit evidence allowlist must be approved before bulk Phase 2 work. Quality and provenance gates do not shrink to fit a date.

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
- [x] Align on the official GM Core PDF as the sole v1 evidence source.
- [x] Align on technology stack and bounded workflow.
- [x] Align on performance, scale, security, privacy, cost, and quality targets.
- [x] Record the original five-day target and supersede it with D-033 after actual-PDF forensics.
- [x] Record the source change from web archive entries to the official GM Core PDF.
- [x] Verify current OpenAI, LangGraph, Chroma, E5, FastAPI, and database guidance.
- [x] Inspect the actual GM Core PDF structure, text layer, outline, page labels, actions, and representative layouts.
- [x] Pilot native-layout and Docling extraction on columns, tables, stat blocks, art-wrapped text, and index transitions.
- [x] Draft the proposed PDF preparation, canonical-data, hybrid-retrieval, validation, promotion, and private-release architecture in D-032.
- [x] Draft the measured delivery-rebaseline gate in D-033.
- [x] Draft [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md).
- [x] Draft [TECHNICAL_SPEC.md](./TECHNICAL_SPEC.md).
- [x] Draft this backlog.
- [x] Draft [DECISION_LOG.md](./DECISION_LOG.md).
- [x] User reviews all four documents.
- [x] Resolve any requested documentation changes (none requested at approval).
- [x] User explicitly approves the complete documentation set.
- [x] Record approval date and any amendments in the decision log.

Exit gate:

- [x] Documentation is explicitly approved.
- [x] No unresolved product or architecture question blocks Phase 1.

## Phase 1 — Foundation, calibration, contracts, and containers

Estimated effort: 10–14 hours, including the 4–6-hour calibration

Goal: create a typed, testable, containerized service skeleton and replace planning assumptions with measured preparation/retrieval evidence.

### Repository and quality foundation

- [x] Confirm the existing Git repository is initialized after documentation approval.
- [x] Add a Python `.gitignore` and editor-independent line-ending policy; ignore the PDF, raw/canonical corpora, QA crops, databases, vectors, model caches, and source-derived reports.
- [x] Create `pyproject.toml` for Python 3.12.
- [x] Select compatible dependency versions and commit a lock file.
- [x] Configure Ruff formatting/linting.
- [x] Configure the selected static type checker.
- [x] Configure pytest markers, including an opt-in `live` marker.
- [x] Add a single local quality command that runs formatting check, lint, typing, and deterministic tests.

### Licensing and provenance foundation

- [x] Confirm the current ORC and Paizo policy requirements before adding any rules text.
- [x] Choose and document the software-code license separately from rules-data licensing.
- [ ] Extract and review the source's complete requested attribution and Reserved Material declaration from printed page 335; store its locator/hash in the manifest.
- [x] Add separate software, private-working-corpus, and ORC-release notice placeholders.
- [x] Add a default-deny release/disclosure checklist covering Git, CI artifacts, images, logs, reports, screenshots, vectors, API excerpts, and remote-model requests.
- [x] Record qualified-review/written-clarification gates for Paizo's current AI terms before remote model use or public operation.
- [x] Ensure the public description says the application is unofficial and not Paizo-endorsed.

### Application skeleton

- [x] Create the package boundaries described in the technical spec.
- [x] Add typed settings with safe defaults and environment validation.
- [x] Add `.env.example` with placeholders only.
- [x] Add request-ID middleware.
- [x] Add structured JSON logging and redaction helpers.
- [x] Implement RFC 9457-style Problem Details models.
- [x] Implement `/health/live`.
- [x] Implement `/health/ready` with placeholder dependency checks that fail honestly.
- [x] Define public request/response Pydantic schemas and discriminated unions.
- [x] Add OpenAPI descriptions for the three outcomes and error contract.

### Relational persistence

- [x] Define SQLAlchemy models for source documents/pages, preparation runs, navigation, sections, elements, tables/cells, index routing, corrections, retrieval units, snapshots, immutable application contracts, development/release channel pointers, evaluation runs, snapshot/suite leases, audit, retrieval hits, and feedback.
- [x] Initialize Alembic.
- [x] Create and manually review the initial migration.
- [x] Enable SQLite foreign keys, WAL, and a documented busy timeout.
- [x] Add one-session-per-request dependency handling.
- [x] Test migration upgrade on an empty temporary database.
- [x] Add migration drift checking.

### Docker Compose foundation

- [x] Create a non-root Python 3.12 application image.
- [x] Add locked dependency installation and efficient Docker layer ordering.
- [x] Add `migrate`, `chroma`, and `api` services plus opt-in `model-bootstrap` and one-shot `prepare` profiles.
- [x] Use a dedicated preparation image target so Docling/layout dependencies are absent from the normal API image.
- [x] Mount the source PDF read-only and keep source-derived artifacts/model caches in ignored private volumes.
- [x] Keep Chroma internal to the Compose network.
- [x] Add persistent named volumes.
- [x] Add health checks and health-based startup ordering.
- [x] Verify no secret is baked into an image or committed (static policy checks; image build remains pending).

### Preparation and hardware calibration gate

- [x] Run the pinned parsers on at least 20 stratified pages/regions covering every known regression archetype plus representative tables and stat blocks.
- [ ] Record parser runtime, automatic reconciliation rate, manual review minutes by layout class, table cells reviewed per hour, correction rate, and peak memory.
- [x] Benchmark pinned E5 CPU document throughput, warm query latency, load time, and peak memory; benchmark Qwen3 only if it fits the target machine without displacing the baseline.
- [ ] Inventory the full source by page/layout class and included table/stat-block workload; forecast with the slower observed class rates plus 25% preparation/review contingency.
- [ ] Record the hardware, slice, raw measurements, forecast formula, resulting range, and risks in the decision log/report.
- [ ] Before Phase 2, explicitly approve the measured rebaseline or narrow the versioned `evidence` allowlist; do not weaken extraction, licensing, sealed-evaluation, or promotion gates.

### Phase 1 verification

- [x] Deterministic tests pass locally.
- [x] Static checks pass.
- [ ] Docker images build.
- [ ] Compose starts Chroma and the API.
- [x] Liveness is healthy under deterministic API tests.
- [x] Readiness correctly reports that no development-channel tuple exists under deterministic API tests.
- [ ] The calibration report supports an approved Phase 2 range and evidence allowlist.

Exit gate:

- [ ] Typed API and database contracts exist.
- [ ] Reproducible container environment works.
- [ ] No rules content has been added without completed provenance checks.
- [ ] The measured schedule/coverage decision is recorded before bulk preparation.

## Phase 2 — Canonical corpus and initial hybrid retrieval

Provisional effort: 12–16 hours, replaced by the Phase 1 calibrated estimate before this phase begins

Goal: implement D-032, produce a reviewable canonical snapshot from the exact PDF, and retrieve it without any OpenAI call.

### Source, model, and safety preflight

- [ ] Create a reviewed source manifest for the 16,518,018-byte PDF and SHA-256 `8D1D540E6E649277342CBB1B09D22F8609302A94D4DEA6A2BDA65179D4C3276E`.
- [ ] Implement pypdf checks for page count/labels, metadata, encryption/permissions, outline/destinations, named destinations, annotations, attachments, JavaScript/actions, and file limits.
- [ ] Require 338 physical pages, 489 resolving outline nodes, and the validated page-label relationship for this revision.
- [ ] Disable PDF actions, external plugins/services, VLM/picture description, full-page OCR, and network model downloads during preparation.
- [ ] Implement explicit model bootstrap with pinned revisions/artifact hashes and offline runtime verification.
- [ ] Fail before extraction on an unreviewed source change; never rewrite or repair the source PDF.

### Three-pass extraction and immutable raw artifacts

- [ ] Save pypdf native-navigation JSON with raw titles, hierarchy, direct destinations, and discrepancies.
- [ ] Save pdfplumber native characters/words/fonts/lines/rectangles/bounding boxes with deterministic coordinate normalization.
- [ ] Configure Docling for local native-text parsing, accurate table structure, parsed pages, and explicitly enabled numbering/style-based heading proposals; keep pypdf authoritative for bookmark hierarchy.
- [ ] Save lossless Docling JSON and complete parser/runtime/options metadata.
- [ ] Implement page-template clustering, repeated rail/header/footer demotion, and exact same-text/same-box glyph deduplication.
- [ ] Preserve the location of every action token and require reaction 61, free-action 34, one-action 153, two-actions 103, and three-actions 16; reject unreviewed replacement/private-use characters and unexpected C0/C1 controls.

### Reconciliation, structure, and review overlays

- [ ] Reconstruct multi-column and art-wrapped reading order from geometry; do not trust PDF object order or plain-text exports.
- [ ] Match Docling elements to native glyph spans by page, bounding box, order, and normalized text; quarantine ambiguous/unmapped items.
- [ ] Reconcile the 489-node outline with visible headings and page order; preserve raw typos while using reviewed display headings.
- [ ] Distinguish true sidebars from the repeated navigation rail.
- [ ] Parse glossary definitions as candidate evidence and index page references/“see” relationships as routing-only aliases/edges.
- [ ] Quarantine Player Core references, unresolved targets, and out-of-scope/Reserved Material terms.
- [ ] Implement immutable correction overlays with old-hash preconditions, source geometry, reviewer, reason, and new identities.

### Canonical corpus and licensing roles

- [ ] Implement canonical section/element/table/cell/index/retrieval-unit repositories and migrations.
- [ ] Store element `raw_text`, `canonical_text`, and `search_text` separately; store each unit's global breadcrumb and `embedding_body` in different fields so the adapter renders the breadcrumb exactly once.
- [ ] Assign `evidence`, `routing_only`, `excluded`, or `review_required` to every element.
- [ ] Assign `licensed_material`, `reserved_material`, `mixed_requires_review`, or `notice_only` independently; default unknown/mixed to fail closed and permit reviewed `notice_only` text only on mandatory legal/attribution surfaces, never in retrieval or model context.
- [ ] Build the explicit v1 section/element allowlist; default-deny Chapter 3 setting material, furniture, art, maps, covers, credits, ads, and legal text from evidence.
- [ ] Implement canonical IDs and source/content/retrieval/corpus version layers from locators, hashes, and versioned contracts.

### Tables, stat blocks, and semantic units

- [ ] Reconcile Docling and pdfplumber table candidates; store reviewed grids, spans, headers, footnotes, native cells, and geometry.
- [ ] Preserve stat-block fields, item name/level/traits, action tokens, lists, examples, and sidebar attachment.
- [ ] Require human verification for every included mechanically meaningful table/diagram and every parser disagreement.
- [ ] Build 300–450-E5-token logical child units; require every fully rendered enabled-adapter input, always E5 and conditionally Qwen3, to fit within the shared 480-token hard ceiling without truncation; never cross unrelated semantic boundaries.
- [ ] Split oversized tables by row group and stat blocks by field; repeat only unit-local table headers or stat-block identity in `embedding_body`, never the separately stored global breadcrumb.
- [ ] Add parent/sibling relationships for later context expansion instead of broad overlap.

### Hybrid indexing and retrieval

- [ ] Build weighted SQLite FTS5 fields for title, reviewed aliases, breadcrumb, and body; pin `unicode61`, `remove_diacritics 2`, token characters `-+`, and the complete creation SQL.
- [ ] Compile at most 32 allowed lexical tokens into escaped quoted terms joined by `OR` and a bound MATCH parameter; skip FTS cleanly for zero tokens and test punctuation/operator injection.
- [ ] Implement the mandatory E5 `query: `/`passage: ` adapter with attention-mask mean pooling, L2 normalization, and truncation rejection.
- [ ] Only if the Phase 1 feasibility gate admits Qwen3, implement its instructed-query/uninstructed-document adapter with last-token pooling, pinned left padding, L2 normalization, and truncation rejection; otherwise record the explicit deferral.
- [ ] Hash the rendered-input templates and pin model revision/files, tokenizer/special tokens, 512-token v1 limit, padding, pooling, output dimension, and normalization; record each document-input hash.
- [ ] Build a new immutable Chroma collection from precomputed vectors, canonical retrieval-unit IDs, and minimal scalar correlation/filter metadata; send no document or citation text to Chroma.
- [ ] Retrieve top 25 BM25 plus top 25 dense candidates; assign stable 1-based ranks and fuse with `Σ 1/(60+rank)`, absent-list contribution zero, and the specified deterministic tie-breakers.
- [ ] Exact-dedupe only matching content-hash/section pairs; initially disable fuzzy suppression; select up to eight with a two-per-section first-pass cap and backfill to six before parent/sibling expansion.
- [ ] Resolve every dense hit against the leased SQLite snapshot before fusion; abort on unknown, duplicate, stale, wrong-role, wrong-contract, or content-hash-mismatched IDs.
- [ ] Assign response-local source IDs only after expansion and resolve all citation data from SQLite.
- [ ] Keep optional cross-encoder reranking behind the selection-set quality/latency gate.
- [ ] Never expose similarity, BM25, RRF, or reranker scores as confidence.

### Validation, development activation, and rollback

- [ ] Generate machine-readable and Markdown extraction/manifest-diff reports.
- [ ] Implement page-specific regression fixtures: page 15 column/list order; page 53 compound DC tables; pages 62/182/218 reviewed visible chapter titles; page 95 table/prose order; pages 103/108/177/217 control-character hygiene; pages 142/144/174 duplicate handling; page 219 art-wrapped order; page 244 stat-block/actions; page 320 two separate 50x4 tables; and page 326 table-to-glossary ownership.
- [ ] Assert all 338 pages and 489 bookmarks are accounted for; the 367 action tokens match their per-kind and page/geometry inventory; all 626 independent PDF.js-baseline text-item overlaps, including 92/9/30 on pages 142/144/174, map to native dedup groups/discrepancies with exactly one canonical survivor before role classification; and no duplicate retrieval unit, furniture, or unreviewed control character leaks into evidence.
- [ ] Require zero known material extraction errors and no unresolved/mixed release class before development activation.
- [ ] Verify the complete SQLite/FTS/Chroma ID/hash sets, counts, and model contract agree; sample numeric vectors only after full identity validation.
- [ ] Prove an identical rebuild yields identical canonical IDs/hashes.
- [ ] Read and lease `(channel, corpus_version_id, collection_name, retrieval_contract_id, application_contract_id)` in one request-start transaction; release in `finally` with bounded crash expiry.
- [ ] Activate only the private `development` channel in Phase 2; retain snapshots referenced by either channel, the two most recent retired snapshots, and a 24-hour grace; clean only unleased rebuildable snapshots.
- [ ] Prove failed activation leaves both channel pointers unchanged, development rollback works, and an in-flight request continues on its leased old tuple during concurrent activation/cleanup.

### Phase 2 verification

- [ ] A first private snapshot is active on `development` only, the `release` channel remains unset, and `/v1/corpus` reports exact channel/source/content/retrieval/application identities, coverage, contracts, reports, and release mode.
- [ ] Readiness fails for missing/failed reports, SQLite/Chroma mismatch, unreviewed outbound content, or missing model artifacts.
- [ ] BM25-only, dense-only, and initial RRF queries return inspectable expected sections without OpenAI.
- [ ] Every result maps to canonical native text, reviewed table cells, or a human-verified transcription with printed page, viewer page, and geometry.
- [ ] The PDF and all source-derived artifacts remain ignored and absent from images/CI/public artifacts.

Exit gate:

- [ ] The approved pipeline has produced an immutable, validated private corpus snapshot.
- [ ] Hybrid retrieval works without any OpenAI call and cannot return non-evidence roles.
- [ ] Citation provenance, update failure, development activation/rollback, and disclosure boundaries are mechanically demonstrated.

## Phase 3 — Bounded workflow and OpenAI generation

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
- [ ] Construct citations from canonical source/snapshot IDs, verified breadcrumb, PDF/viewer/printed pages, geometry or cell coordinates, exact excerpt, representation method, and content hash.
- [ ] Verify excerpts are exact stored text.
- [ ] Withhold invalid output from the API.
- [ ] Test invented IDs, locators, excerpts, and orphaned citations.

### API integration

- [ ] Implement `POST /v1/questions`.
- [ ] Implement supported-scope detection and typed 422 response.
- [ ] Connect conversation IDs and TTL state.
- [ ] Return corpus, usage, and timing metadata.
- [ ] Map provider, retrieval, validation, and timeout failures to typed errors.
- [ ] Add API examples for all three outcomes.

### Phase 3 verification

- [ ] Direct answer case returns exact canonical citations.
- [ ] Missing-fact case asks one focused clarification.
- [ ] An unresolved GM-adjudication edge case produces a neutral Ruling Request.
- [ ] No response claims universal rules silence from retrieval alone.
- [ ] Invalid citations never cross the API boundary.
- [ ] A live-provider smoke test runs only if it is explicitly authorized, budgeted, and the legal/outbound-disclosure gate is cleared; otherwise record it as intentionally blocked.

Exit gate:

- [ ] All three semantic outcomes work end to end with fakes.
- [ ] At least one explicitly authorized live-provider smoke case works, or the unmet legal/provider gate is reported without substituting a fake claim.
- [ ] Model and retry behavior is demonstrably bounded.

## Phase 4 — Evaluation, security, audit, and observability

Estimated effort: 8–10 hours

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
- [ ] Log model, prompt, source, content snapshot, retrieval contract, corpus, and validation-report versions/hashes.
- [ ] Log token counts, retry counts, and sanitized errors.
- [ ] Verify raw questions, answers, excerpts, and secrets are redacted.
- [ ] Add readiness checks for schema, Chroma, corpus, and the approved retrieval contract.

### Security controls

- [ ] Enforce request and body size limits.
- [ ] Add source-data prompt-injection defenses.
- [ ] Keep CORS deny-by-default.
- [ ] Add service API-key enforcement for non-local bind mode.
- [ ] Add a small in-memory rate limit for exposed demo mode or document the reverse-proxy enforcement point.
- [ ] Fail startup for unsafe exposed-mode configuration.
- [ ] Add tests for prompt injection, source injection, secret leakage, and session crossover.
- [ ] Enforce and test outbound release classification before any retrieved text reaches a remote provider.
- [ ] Scan Git, CI artifacts, reports, screenshots, logs, databases, vectors, and image layers for source-derived content before release.

### Golden dataset

- [ ] Create the real-corpus golden set in an ignored private directory and record a deterministic manifest hash; never commit its questions, expected source IDs/passages, reviewer notes, or per-case outputs by default.
- [ ] Author 12 direct-answer cases.
- [ ] Author 8 clarification cases.
- [ ] Author 10 Ruling Request cases.
- [ ] Author at least 3 adversarial cases.
- [ ] Author at least 3 unsupported-scope cases.
- [ ] Label expected source sections and acceptable alternatives.
- [ ] Include exact-term/number, paraphrase, index-alias, table, multi-evidence, neighboring-rule hard-negative, and unsupported-scope retrieval cases.
- [ ] Label required/prohibited claims and reason codes.
- [ ] Split the cases into stratified development, selection, and sealed acceptance partitions, initially 20/8/8.
- [ ] Record a rule that inspected acceptance failures become development evidence and require a newly authored sealed acceptance set.
- [ ] Human-review all labels.

### Local evaluation runner

- [ ] Load and validate golden-set schema.
- [ ] Calculate hit@1 and hit@5.
- [ ] Calculate mean reciprocal rank, multi-evidence recall, and retrieval metrics by query class.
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
- [ ] Generate the real-PDF extraction report locally: counts, anomalies, table review, roles/classes, regression pages, and deterministic hashes.
- [ ] Keep real-PDF golden questions/labels/passages/results ignored; commit only schemas, genuinely synthetic fixtures, and release-scanned safe aggregate reports.

### Performance harness

- [ ] Add 200-operation warm retrieval benchmark.
- [ ] Add 10-client API load test with fake model providers.
- [ ] Capture machine and configuration details.
- [ ] Keep cold-start and warm latency separate.

### Phase 4 verification

- [ ] Deterministic test suite passes.
- [ ] Security/adversarial tests pass.
- [ ] Golden data validates.
- [ ] Evaluation runner produces a complete baseline report.
- [ ] Local load harness produces p50/p95/p99 and error counts.

Exit gate:

- [ ] Quality and security are measurable.
- [ ] No acceptance claim relies on “it looks right.”
- [ ] Audit behavior matches the privacy contract.

## Phase 5 — Tuning, acceptance report, and interview demo

Estimated effort: 6–8 hours

Goal: tune only from evidence, freeze a reproducible v1, and prepare a concise technical demonstration.

### Retrieval and workflow tuning

- [ ] Run the development retrieval set.
- [ ] Tune on development data and compare `multilingual-e5-small` with optional `Qwen3-Embedding-0.6B` on the same selection split and measured local hardware.
- [ ] Run BM25-only, dense-only, RRF, and RRF-plus-reranker ablations on development/selection data only.
- [ ] Select the smallest pinned retrieval candidate that passes selection-set quality, warm latency, memory, and license gates without opening acceptance data.
- [ ] Tune the approved retrieval parameters one variable at a time.
- [ ] Add thresholds only if evaluation demonstrates a reliable benefit.
- [ ] Rebuild a new immutable collection/snapshot and use the D-032 development-activation process after every retrieval-contract change.
- [ ] Tune prompts and evidence-assessment/generation behavior only for failures measured on development data, using selection data for the final choice.
- [ ] Assign new prompt versions after changes.
- [ ] Re-run the full deterministic suite after each tuning decision.

### Live model evaluation

- [ ] Confirm the legal/outbound-disclosure gate before sending any source text to OpenAI; if it is not cleared, keep this section blocked and use deterministic fakes only.
- [ ] Confirm API budget before starting.
- [ ] Run development/selection cases with the cost-balanced default; never use sealed acceptance cases for prompt or model comparison.
- [ ] Record actual model, reasoning, tokens, latency, and errors.
- [ ] Compare `gpt-5.6-sol` only on a predeclared development/selection subset if budget permits.
- [ ] Keep the stronger model only where a measured quality gain justifies cost/latency.
- [ ] Freeze the complete end-to-end contract: source/corpus/retrieval IDs, embedding/reranker, assessor and generation models, prompts, schemas, thresholds, routing, rewrite/retry budgets, and citation-repair behavior.
- [ ] Write its immutable `application_contracts` record and atomically attach that ID to the matching `development` tuple before end-to-end testing.
- [ ] Start acceptance by atomically recording the exact application/corpus/collection/retrieval tuple, private golden-manifest hash, code/lock hash, and a suite-scoped lease; make every case use that run tuple rather than rereading a channel.
- [ ] Run the sealed acceptance partition exactly once, store metrics/report hash on the immutable-input run, release the suite lease, and complete human faithfulness/usefulness review; if inspected failures drive changes, author a new sealed set before another final claim.
- [ ] If the legal/provider gate prevents this run, report final acceptance as blocked; deterministic fakes prove control flow, not live answer quality.
- [ ] After sealed acceptance and legal/disclosure gates pass, verify the passed evaluation-run record and atomically copy precisely its immutable corpus/application tuple and report hash to `release`; prove release rollback does not affect `development`.
- [ ] Prove a concurrent development-pointer change cannot alter a running acceptance suite and that failed/mismatched/mutated-input evaluation records cannot reach `release`.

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
- [ ] Add setup, model-bootstrap, private preparation, correction/review, development activation, release promotion/rollback, configuration, evaluation, and test commands.
- [ ] Add license/provenance notices and the unofficial-project statement.
- [ ] Prepare a deterministic Rules Answer demo case.
- [ ] Prepare a deterministic Clarification Needed demo case.
- [ ] Prepare the unstable-ceiling GM-adjudication Ruling Request demo case.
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
- [ ] Release audit finds no PDF, private corpus, source-derived database/vector/crop, unreviewed excerpt, or Reserved Material in any distributable surface.
- [ ] The `release` channel points to the exact sealed-accepted application/corpus tuple, and exposed-mode readiness rejects `development`.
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

### Future data sources and preparation

- [ ] Decide future source expansion and data-preparation capabilities separately after v1

## Definition of done

v1 is done only when:

- the approved PRD behavior is implemented;
- the three outcomes and unsupported-scope behavior are tested;
- exact citations are mechanically enforced;
- the development and release channel tuples are versioned, reproducible, and never conflated;
- the approved data-preparation design is implemented and safely handles failures;
- the golden-set thresholds pass or deviations are explicitly accepted;
- security/privacy tests pass;
- real performance and cost measurements are recorded;
- Docker setup works from clean instructions; and
- the project can be demonstrated and explained without relying on hidden manual steps.

## Session handoff

Update this block at the end of every project work session.

- **Current phase:** Phase 1 — foundation, calibration, contracts, and containers
- **Last completed item:** Automated 20-page parser/E5/Qwen3 calibration and D-034 CPU-baseline decision
- **Verification evidence:** Exact PDF preflight passed; private calibration reports recorded; deterministic API/schema/security/migration/container-policy tests pass; Ruff and strict mypy pass; migration drift check reports no changes
- **Next task:** Conduct timed human reconciliation/review on the sample, inventory the full source workload, calculate the 25% contingency forecast, and obtain explicit Phase 2 range/allowlist approval
- **Blockers:** Docker is not installed on this host, so image/Compose smoke verification is pending; D-033 human-review and explicit rebaseline gate remains open; remote-model/public-release qualified review remains intentionally closed
- **New decisions to log:** D-034 pins the measured toolchain/E5 baseline and defers Qwen3 on this CPU due to latency and throughput
