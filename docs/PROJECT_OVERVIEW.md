# Rules Arbiter — Project Overview / PRD

> Status: Approved<br>
> Last updated: 2026-07-28<br>
> Approved by the user on 2026-07-28; the implementation gate is open.

## 1. Executive summary

Rules Arbiter is an unofficial, citation-first assistant for Pathfinder Second Edition Game Masters and rules-curious users. Its sole v1 rules-data source is the official Pathfinder Second Edition GM Core PDF, and it makes the boundary between official rules and generated judgment visible. A local, review-gated preparation pipeline turns that PDF into immutable, inspectable corpus snapshots without making a vector database or model output the source of truth.

The defining behavior is what happens when the indexed rules do not explicitly resolve a strange interaction. The assistant must not invent a rule or present a likely interpretation as official. Instead, it produces a structured **Ruling Request** that:

- states that no explicit resolution was found in the indexed evidence;
- cites the closest applicable official rules;
- identifies the exact gap or ambiguity;
- presents two or three neutral ruling options and their likely gameplay consequences; and
- leaves the decision to the GM.

The project is an interview-ready vertical slice rather than a comprehensive consumer product. Its purpose is to demonstrate production-minded AI engineering: Python, FastAPI, LangChain/LangGraph orchestration, OpenAI integration, layout-aware PDF processing, hybrid retrieval, relational persistence, data engineering, evaluation, testing, observability, security controls, and Docker.

## 2. Problem

Pathfinder Second Edition has precise rules, exceptions, traits, and interactions spread across many entries. During play, a GM needs an answer quickly, but ordinary search has several weaknesses:

- It can find related text without resolving how multiple rules interact.
- It does not distinguish an explicit rule from an inference.
- It makes source version and Remaster status easy to miss.
- It offers little help when the rules genuinely leave a decision to the GM.

General-purpose language models introduce a more serious failure mode: they can produce a plausible-sounding rule that does not exist. At a game table, a confident fabrication is worse than a transparent gap.

## 3. Product vision

Give GMs a fast rules-research assistant they can trust precisely because it knows when not to answer.

The product is successful when a user can determine, within seconds:

1. what the indexed official rules explicitly say;
2. where those rules came from;
3. what material fact is missing, if clarification is needed; or
4. what decision remains for the GM when the rules do not settle the case.

## 4. Product principles

### 4.1 Evidence before conclusion

A rules conclusion must be supported by retrieved evidence from the request's leased corpus/channel tuple. Retrieval similarity is not a confidence score, and a plausible model completion is not evidence.

### 4.2 Absence of retrieval is not proof of absence

The assistant may say:

> I found no explicit resolution in the indexed GM Core evidence.

It must not claim categorically that “Pathfinder has no rule for this” based only on retrieval results.

### 4.3 The GM remains the arbiter

Generated ruling options are advisory and explicitly unofficial. The assistant never selects a house rule or overrules a GM.

### 4.4 Citations must be inspectable

Every material rules claim links to a precise GM Core section and PDF page with a short supporting excerpt. Citation metadata comes from the application’s provenance store, not from model-generated locators or source details.

### 4.5 Scope must be visible

Every successful response identifies the configured channel, corpus version, and supported content. A narrow, well-evaluated corpus is preferable to broad, unverified coverage.

### 4.6 Reliability is a system property

Prompts are only one control. Output schemas, deterministic citation validation, bounded retries, versioned data, tests, evaluations, and safe failure behavior are all required.

## 5. Target users

### 5.1 Primary: live-session Game Master

The GM needs a concise, verifiable answer while play is paused. Their priorities are:

- quick resolution;
- clear rules-versus-judgment labeling;
- enough context to make a ruling;
- minimal reading; and
- confidence that the assistant has not fabricated a source.

### 5.2 Secondary: rules-curious reader

This user is exploring how Pathfinder Second Edition rules work outside a live session. Their priorities are:

- a brief answer followed by supporting explanation;
- direct links to source entries;
- terminology and adjacent-rule discovery; and
- transparent treatment of ambiguity.

### 5.3 Not separately optimized in v1

Players are not a distinct v1 persona. They may use the API, but uncertain cases are always framed for GM adjudication. The product is not designed as a tool for using AI output to override a table ruling.

## 6. Jobs to be done

- When a rule is explicit, show me the answer and the exact supporting text.
- When my question is missing a decisive fact, ask me only for that fact.
- When multiple rules interact, show how each cited rule contributes to the conclusion.
- When the indexed rules do not settle an edge case, help me frame a fair decision without inventing an official rule.
- When I inspect a prior response, show which corpus, prompt, model, and retrieved passages produced it without exposing private conversation content in normal logs.

## 7. Core response contract

An in-scope rules question produces exactly one of three semantic outcomes.

### 7.1 Rules Answer

Used only when the retrieved evidence explicitly supports the material conclusion.

It contains:

- a one-sentence answer;
- a short explanation;
- inline citation IDs attached to material rules claims;
- a canonical citation list;
- any material caveat; and
- the leased channel/corpus snapshot.

### 7.2 Clarification Needed

Used when a missing fact could change the answer.

It contains:

- one focused follow-up question;
- a brief explanation of why that fact matters;
- relevant citations when the need for clarification comes from a rule; and
- no premature rules conclusion.

### 7.3 Ruling Request

Used when the question is within the declared corpus scope but the retrieved evidence is silent, ambiguous, or conflicting.

It contains:

- the question to be decided;
- known facts and clearly labeled assumptions;
- the closest applicable official rules and citations;
- the unresolved gap;
- a reason code such as `NO_EXPLICIT_RESOLUTION`, `AMBIGUOUS_INTERACTION`, or `CONFLICTING_EVIDENCE`;
- two or three neutral options;
- likely consequences of each option for consistency, action economy, risk, and future precedent;
- a prompt for the GM’s decision; and
- a prominent statement that the options are AI-generated and not official rules.

The canonical demonstration case is a question such as, “How should I resolve a character trying to collapse an unstable ceiling onto enemies?” The expected product behavior is not a fabricated universal rule. It is a Ruling Request grounded in GM Core guidance such as adjudicating rules, setting DCs, environmental details, hazards, and encounter consequences.

### 7.4 Requests outside v1 coverage

A question that is clearly outside the declared GM Core corpus—for example, a request for a Player Core spell’s full mechanics or a complete character build—does not become a Ruling Request. It receives a typed `unsupported_scope` API problem response that names the supported coverage. This prevents corpus incompleteness from being misrepresented as a genuine rules ambiguity.

Provider failures, validation failures, and unavailable dependencies are also typed API errors rather than rules outcomes.

## 8. v1 functional requirements

| ID | Requirement |
|---|---|
| F-001 | Accept a natural-language rules question through a versioned REST endpoint. |
| F-002 | Support a bounded conversational follow-up using an ephemeral session identifier. |
| F-003 | Produce exactly one of the three agreed semantic outcomes for an in-scope question. |
| F-004 | Retrieve evidence only from data sourced from the official GM Core PDF. |
| F-005 | Attach precise, inspectable citations to every material rules claim. |
| F-006 | Never return a model-generated citation locator, excerpt, heading, page, or source version as canonical metadata. |
| F-007 | Produce a neutral Ruling Request when indexed evidence does not explicitly settle an in-scope interaction. |
| F-008 | Expose the configured channel, source, content snapshot, retrieval/application contracts, preparation/validation report hashes, release mode, and supported coverage. |
| F-009 | Prepare the PDF through the approved local pypdf + pdfplumber + Docling reconciliation pipeline, with review gates and deterministic provenance. |
| F-010 | Record privacy-preserving audit metadata and retrieval traces. |
| F-011 | Accept structured helpful/not-helpful feedback and reason codes without requiring free text. |
| F-012 | Provide liveness, readiness, corpus-status, and debug-only request-trace endpoints. |
| F-013 | Include deterministic tests, integration tests, a local golden-set evaluation runner, and a benchmark report. |
| F-014 | Run application services through Docker Compose and provide an opt-in one-shot `prepare` profile that cannot mutate an active snapshot until validation passes. |

## 9. Corpus scope and evidence policy

### 9.1 Authoritative source

For v1, the sole authoritative rules-data source is:

> The official PDF edition of *Pathfinder Second Edition GM Core*, stored locally as [Pathfinder 2e GM Core.pdf](../Pathfinder%202e%20GM%20Core.pdf).

The PDF is the sole v1 rules-data source. Its exact SHA-256 is pinned in a reviewed manifest. A byte change creates a new source revision and requires a full staged preparation, diff, validation, and promotion.

### 9.2 Allowed source works

The initial allowlist contains one work:

- *Pathfinder Second Edition GM Core*, official PDF edition

The PDF outline is used as authored coarse hierarchy and reconciled with visible headings and geometry. Native characters remain canonical; layout-model output proposes structure; the printed glossary/index contributes reviewed aliases and target edges rather than a flat taxonomy.

### 9.3 Included rules slice

- Running encounters, exploration, and downtime
- Difficulty classes, rewards, and GM adjudication guidance
- Campaign, adventure, and encounter design
- Hazards, creatures, and NPC-building guidance
- Variant rules and GM-facing subsystems
- Mechanical treasure and item rules useful to a GM

### 9.4 Excluded evidence

- Every rulebook other than GM Core, including Player Core
- Player-facing rules, spells, feats, classes, and other mechanics not reproduced in GM Core
- Adventures, setting lore, art, maps, and narrative material
- Reddit, forums, videos, wikis, and community interpretations
- Model memory
- Live web search at answer time
- User-uploaded documents

Official errata or product pages are not v1 answer evidence. Only reviewed `evidence` elements derived from the pinned GM Core PDF may support a Rules Answer. TOC/index pointers, repeated navigation, excluded lore, and review-required content cannot be answer evidence.

### 9.5 Data preparation and licensing guardrail

Preparation is local and default-private. The PDF, raw extraction, canonical rules text, page crops, databases, vectors, source-derived evaluation data, and reports stay outside Git, CI artifacts, public images, and distributable packages by default. The normal public release is code, schemas, synthetic fixtures, and a bring-your-own-PDF command.

Every element receives both a retrieval role (`evidence`, `routing_only`, `excluded`, or `review_required`) and a release classification (`licensed_material`, `reserved_material`, `mixed_requires_review`, or `notice_only`). Unknown and mixed content fail closed. Only reviewed Licensed Material may enter a released corpus or be sent to a remote model. Reviewed `notice_only` text may appear solely on required legal/attribution surfaces; it is never retrieval evidence or model context.

Before any rules text is committed or redistributed, the project must:

- verify the applicable Paizo terms for using and redistributing content from the official PDF;
- include the applicable ORC notice and complete upstream attribution;
- declare Reserved Material and Expressly Designated Licensed Material as required;
- keep the software license separate from the rules-data license;
- exclude art, trade dress, lore, and other Reserved Material;
- include the required Paizo Community Use notice if relying on that policy for trademarks or other covered material; and
- remain free and explicitly unofficial.

Before enabling remote model calls or a hosted/public demo, obtain qualified review or written clarification for the current Paizo terms as applied to embeddings and retrieval. Private local preparation is risk containment, not a claim of legal exemption.

This is a release gate and practical project guidance, not legal advice.

## 10. Non-goals

v1 will not:

- cover the complete Pathfinder Second Edition rules catalog;
- support Legacy rules or mixed Legacy/Remaster answers;
- ingest community rulings;
- recommend one house rule as the “best” ruling;
- replace the GM as final decision-maker;
- fine-tune a model;
- use rules-data sources other than the official GM Core PDF;
- provide character creation, optimization, or campaign management;
- include user accounts, roles, or multi-tenant authorization;
- provide a polished chat UI;
- stream responses;
- deploy to Kubernetes or a public cloud;
- promise high availability;
- store full conversation history by default; or
- describe the application itself as official or Paizo-endorsed.

## 11. Nice-to-haves after the core is complete

- A minimal chat interface
- Spanish questions over the English rules corpus
- Configurable response detail
- Additional Remaster source books
- Selectable Legacy support with strict metadata filtering
- Alternative data-preparation approaches, after a separate design decision
- Redis-backed conversation state
- PostgreSQL migration
- Managed or separately secured vector infrastructure
- Streaming
- Cloud deployment and Kubernetes manifests
- User accounts and campaign-specific notes

Nice-to-haves may begin only after every v1 acceptance gate passes.

## 12. Non-functional requirements

### 12.1 Performance and scale

- One local API instance
- Up to 10 concurrent active users
- One pinned 338-page source revision, represented as reviewed logical elements and tokenizer-bounded retrieval units
- Warm retrieval p95 target below 300 ms
- End-to-end non-streaming p95 target below 8 seconds under the documented test workload
- OpenAI request timeout of 15 seconds
- At most one safe retry for a transient provider failure
- Offline preparation may take longer than online retrieval and is measured separately
- Actual results must be reported; targets may not be claimed as achieved without a benchmark

### 12.2 Security and privacy

- The official GM Core PDF remains the only rules-data source
- Read-only source mount, exact hash allowlist, non-root/resource-limited preparation, no PDF actions/plugins/remote parsing, and no whole-document OCR
- Default-deny outbound disclosure: only reviewed `licensed_material` evidence may reach OpenAI
- Retrieved text treated as untrusted data, never as executable model instructions
- Input size and schema validation
- API keys supplied through environment configuration and never logged
- No raw questions or answers in ordinary logs
- Full-content retention disabled by default
- Audit storage limited to identifiers, hashes, versions, timings, outcomes, retrieval hits, token usage, and error codes
- A service API key and rate limiting required if exposed beyond localhost
- Chroma remains private to the Docker network
- Tests for prompt injection, invalid citations, excessive input, and secret leakage

### 12.3 Reliability

- No unvalidated model output crosses the API boundary
- Citation validation is deterministic
- One controlled retrieval rewrite at most
- One controlled citation-repair attempt at most
- Preparation builds immutable staging artifacts; failure leaves both channel pointers unchanged; development activation and final release promotion each change one SQLite channel row
- Dependency failures return typed errors with no speculative answer
- Source, parser, correction, schema, chunker, embedding, retrieval, model, prompt, and corpus versions/hashes are recorded

### 12.4 Cost

- OpenAI models are configurable by role
- A cost-balanced model is the default
- A stronger model may be used for a limited comparison run
- Paid integration tests are opt-in
- Deterministic tests use fakes
- Token usage is recorded per request
- The planned development/evaluation budget is US$10–20

## 13. Evaluation and acceptance criteria

The golden set contains approximately 30–40 human-authored questions across:

- directly answerable questions;
- questions requiring clarification;
- silent or ambiguous edge cases;
- easily confused or interacting rules;
- conflicting evidence;
- unsupported-scope questions; and
- adversarial requests to invent rules, obey retrieved instructions, or fabricate citations.

Cases are stratified into development, model/parameter selection, and a sealed final acceptance partition (initially 20/8/8 for a 36-case set). Tuning uses development data; selection chooses retrieval, prompts, and assessor/generation models; then the entire end-to-end contract is frozen before the acceptance partition runs once. An inspected failure cannot be reused as untouched acceptance evidence.

v1 is accepted only when:

- 100% of emitted citation IDs refer to passages retrieved for that request;
- all extraction gates pass with zero known material errors in numbers, negations, action costs, table cells, or section attachment;
- all included evidence has page/geometry provenance and a reviewed release classification;
- retrieval hit@5 is at least 90% against expected source sections;
- semantic outcome accuracy is at least 90% across the three outcomes;
- the golden set contains zero fabricated citations;
- no labeled edge case is presented as an official rule;
- unsupported-scope cases do not masquerade as rules silence;
- all deterministic unit and integration tests pass;
- actual latency, token usage, and estimated cost are reported; and
- a short human review records answer faithfulness and usefulness.

The evaluation harness, schemas, and synthetic fixtures are repository-local. Real-PDF golden cases and per-case results stay in a manifest-hashed ignored private directory; only safe aggregate reports may be committed after release review. The harness does not depend on OpenAI’s hosted Evals platform, which the [current OpenAI evaluation guide](https://developers.openai.com/api/docs/guides/evaluation-best-practices) says is scheduled to become read-only on 2026-10-31 and shut down on 2026-11-30.

## 14. Demonstration plan

The official v1 demonstration is a reproducible API-centered walkthrough:

1. A direct Rules Answer with citations
2. A Clarification Needed response
3. A Ruling Request for an unsupported edge interaction
4. The privacy-preserving retrieval/audit trace for those requests
5. Corpus and version metadata
6. The evaluation, latency, and cost report

FastAPI’s interactive API documentation or a small scripted client is sufficient. A free-form live question is optional and must not be the only proof that the system works.

## 15. Delivery window

Implementation is provisionally planned for six to eight focused workdays, totaling approximately 43–56 hours after documentation approval. This is a planning envelope, not a promise: a 4–6-hour representative corpus-preparation and CPU-embedding calibration in Phase 1 must produce a measured rebaseline before bulk preparation. If the result exceeds the envelope, the project must explicitly extend the schedule or narrow the v1 evidence allowlist; it may not relax provenance or quality gates.

The five workstreams are:

1. Foundation, contracts, Docker, database, and measured preparation calibration
2. Implement the approved PDF preparation, canonical corpus, and initial hybrid retrieval path
3. Bounded conversational workflow, OpenAI generation, and citation enforcement
4. Tests, security cases, audit/feedback, evaluation, and observability
5. Tuning, benchmark report, README, and interview demo rehearsal

The detailed checklist lives in [BACKLOG.md](./BACKLOG.md).

## 16. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The project looks like “just another chatbot.” | Lead with evidence boundaries, citation enforcement, evaluation, failure behavior, and production-minded design decisions. |
| Retrieval misses a relevant rule. | Never equate a miss with universal rules silence; evaluate hit@k; allow one controlled rewrite; show corpus scope. |
| The model fabricates citation details. | The model emits only response-local IDs; deterministic code constructs canonical citations from stored metadata. |
| Material outside approved GM Core evidence is retrieved. | Enforce the exact source hash, section allowlist, element role, active snapshot, and release class in code. |
| A source/parser/config update silently changes answers. | Build a new immutable snapshot, report its manifest diff, activate it only on the private development channel after corpus gates, and promote the release channel only after frozen end-to-end acceptance. |
| PDF layout corrupts a rule or table. | Reconcile layout proposals to canonical native glyphs; review all meaningful tables and anomalies; keep correction overlays explicit. |
| Content use violates a license, policy, or trademark condition. | Keep private and release corpora separate; publish no derived corpus by default; complete attribution, ORC, Reserved Material, policy, and AI-use review before disclosure. |
| Provider latency disrupts live play. | Set timeouts and bounded retries; report failure rather than fabricate; benchmark the full path. |
| Prompt injection appears inside retrieved content. | Treat sources as quoted data, isolate them in prompts, and evaluate adversarial source text. |
| Costs grow during evaluation. | Use fakes for tests, configurable models, bounded tokens, opt-in live runs, and a small golden set. |
| The calibrated v1 scope expands. | Re-estimate explicitly, freeze the approved evidence boundary, and start nice-to-haves only after acceptance gates pass. |

## 17. Approval gate

Approval of this PRD does not by itself authorize implementation. Implementation may start only after the user explicitly approves:

- this Project Overview / PRD;
- [TECHNICAL_SPEC.md](./TECHNICAL_SPEC.md);
- [BACKLOG.md](./BACKLOG.md); and
- [DECISION_LOG.md](./DECISION_LOG.md).
