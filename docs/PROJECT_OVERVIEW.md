# Rules Arbiter — Project Overview / PRD

> Status: Draft for approval  
> Last updated: 2026-07-24  
> Implementation gate: **No implementation may begin until the user explicitly approves all four project documents.**

## 1. Executive summary

Rules Arbiter is an unofficial, citation-first assistant for Pathfinder Second Edition Game Masters and rules-curious users. It answers questions from a deliberately limited, versioned corpus of Remastered rules and makes the boundary between official rules and generated judgment visible.

The defining behavior is what happens when the indexed rules do not explicitly resolve a strange interaction. The assistant must not invent a rule or present a likely interpretation as official. Instead, it produces a structured **Ruling Request** that:

- states that no explicit resolution was found in the indexed evidence;
- cites the closest applicable official rules;
- identifies the exact gap or ambiguity;
- presents two or three neutral ruling options and their likely gameplay consequences; and
- leaves the decision to the GM.

The project is an interview-ready vertical slice rather than a comprehensive consumer product. Its purpose is to demonstrate production-minded AI engineering: Python, FastAPI, LangChain/LangGraph orchestration, OpenAI integration, Hugging Face embeddings, vector search, relational persistence, ETL, evaluation, testing, observability, security controls, and Docker.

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

A rules conclusion must be supported by retrieved evidence from the active corpus snapshot. Retrieval similarity is not a confidence score, and a plausible model completion is not evidence.

### 4.2 Absence of retrieval is not proof of absence

The assistant may say:

> I found no explicit resolution in the indexed SRD evidence.

It must not claim categorically that “Pathfinder has no rule for this” based only on retrieval results.

### 4.3 The GM remains the arbiter

Generated ruling options are advisory and explicitly unofficial. The assistant never selects a house rule or overrules a GM.

### 4.4 Citations must be inspectable

Every material rules claim links to a precise source entry and a short supporting excerpt. Citation metadata comes from the application’s provenance store, not from model-generated URLs or source details.

### 4.5 Scope must be visible

Every successful response identifies the active corpus version and its supported content. A narrow, well-evaluated corpus is preferable to broad, unverified coverage.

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
- the active corpus snapshot.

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

The canonical demonstration case is a question such as, “Can I use Create Water inside a monster’s lungs?” The expected product behavior is not a yes/no invention. It is a Ruling Request grounded in the spell entry and adjacent rules such as targeting, range, creation, and line of effect.

### 7.4 Requests outside v1 coverage

A question that is clearly outside the declared encounter-and-spell corpus—for example, a request to optimize a complete character build—does not become a Ruling Request. It receives a typed `unsupported_scope` API problem response that names the supported coverage. This prevents corpus incompleteness from being misrepresented as a genuine rules ambiguity.

Provider failures, validation failures, and unavailable dependencies are also typed API errors rather than rules outcomes.

## 8. v1 functional requirements

| ID | Requirement |
|---|---|
| F-001 | Accept a natural-language rules question through a versioned REST endpoint. |
| F-002 | Support a bounded conversational follow-up using an ephemeral session identifier. |
| F-003 | Produce exactly one of the three agreed semantic outcomes for an in-scope question. |
| F-004 | Retrieve evidence only from the active allowlisted Remaster corpus snapshot. |
| F-005 | Attach precise, inspectable citations to every material rules claim. |
| F-006 | Never return a model-generated citation URL, excerpt, heading, page, or source version as canonical metadata. |
| F-007 | Produce a neutral Ruling Request when indexed evidence does not explicitly settle an in-scope interaction. |
| F-008 | Expose the active corpus identity, coverage, and snapshot timestamp. |
| F-009 | Ingest the corpus through a separate, repeatable, idempotent pipeline. |
| F-010 | Record privacy-preserving audit metadata and retrieval traces. |
| F-011 | Accept structured helpful/not-helpful feedback and reason codes without requiring free text. |
| F-012 | Provide liveness, readiness, corpus-status, and debug-only request-trace endpoints. |
| F-013 | Include deterministic tests, integration tests, a local golden-set evaluation runner, and a benchmark report. |
| F-014 | Run the API, vector service, migrations, and one-shot ingestion through Docker Compose. |

## 9. Corpus scope and evidence policy

### 9.1 Meaning of “official Pathfinder Second Edition SRD”

For v1, this phrase means:

> A versioned, allowlisted snapshot of Remastered rules entries published by Archives of Nethys, Pathfinder’s official rules archive.

This operational definition is intentionally narrower than “everything available on Archives of Nethys.” A [joint Paizo–Archives of Nethys statement dated 2026-07-24](https://www.archivesofnethys.com/movingforward.html) confirms that Archives of Nethys remains an official rules archive.

### 9.2 Allowed source works

The initial allowlist is limited to:

- [Player Core — Archives of Nethys source ID 216](https://2e.aonprd.com/Sources.aspx?ID=216)
- [GM Core — Archives of Nethys source ID 218](https://2e.aonprd.com/Sources.aspx?ID=218)

The ingestion manifest must pin the exact entry URLs, source IDs, snapshot timestamp, printed page/section where available, errata label, and content hashes. Entries labeled `Legacy Content` are rejected.

### 9.3 Included rules slice

- General terminology and relevant traits
- Actions, reactions, activities, and action economy
- Checks, saving throws, and DCs
- Movement, range, reach, targeting, areas, cover, and line of effect
- Encounter rules
- Conditions
- Damage, healing, dying, and death
- Spellcasting rules
- Approximately 25–40 selected Player Core spells chosen for useful interactions and edge cases
- Relevant GM adjudication guidance from GM Core

### 9.4 Excluded evidence

- Legacy rules
- Other rulebooks in v1
- Adventures, setting lore, art, maps, and narrative material
- Reddit, forums, videos, wikis, and community interpretations
- Model memory
- Live web search at answer time
- User-uploaded documents

Official errata pages may be used to verify that a snapshot is current, but they are not answer evidence if the literal v1 policy remains SRD-only.

### 9.5 Acquisition and licensing guardrail

The runtime does not crawl Archives of Nethys. v1 uses a manually reviewed source manifest and an offline snapshot prepared before ingestion.

Before any rules text is committed or redistributed, the project must:

- verify the current Archives of Nethys and Paizo terms;
- include the applicable ORC notice and complete upstream attribution;
- declare Reserved Material and Expressly Designated Licensed Material as required;
- keep the software license separate from the rules-data license;
- exclude art, trade dress, lore, and other Reserved Material;
- include the required Paizo Community Use notice if relying on that policy for trademarks or other covered material; and
- remain free and explicitly unofficial.

This is a release gate and practical project guidance, not legal advice.

## 10. Non-goals

v1 will not:

- cover the complete Pathfinder Second Edition rules catalog;
- support Legacy rules or mixed Legacy/Remaster answers;
- ingest community rulings;
- recommend one house rule as the “best” ruling;
- replace the GM as final decision-maker;
- fine-tune a model;
- accept arbitrary files, PDFs, or URLs;
- perform OCR;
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
- OCR and user-supplied documents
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
- Up to approximately 10,000 indexed chunks
- Warm retrieval p95 target below 300 ms
- End-to-end non-streaming p95 target below 8 seconds under the documented test workload
- OpenAI request timeout of 15 seconds
- At most one safe retry for a transient provider failure
- Ingestion runs separately and never blocks online requests
- Actual results must be reported; targets may not be claimed as achieved without a benchmark

### 12.2 Security and privacy

- No arbitrary source ingestion
- Source allowlist enforced before indexing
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
- Failed ingestion never replaces the active corpus
- Dependency failures return typed errors with no speculative answer
- Model, prompt, embedding, chunker, corpus, and schema versions are recorded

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

v1 is accepted only when:

- 100% of emitted citation IDs refer to passages retrieved for that request;
- retrieval hit@5 is at least 90% against expected source sections;
- semantic outcome accuracy is at least 90% across the three outcomes;
- the golden set contains zero fabricated citations;
- no labeled edge case is presented as an official rule;
- unsupported-scope cases do not masquerade as rules silence;
- all deterministic unit and integration tests pass;
- actual latency, token usage, and estimated cost are reported; and
- a short human review records answer faithfulness and usefulness.

The evaluation harness is repository-local. It does not depend on OpenAI’s hosted Evals platform, which the [current OpenAI evaluation guide](https://developers.openai.com/api/docs/guides/evaluation-best-practices) says is scheduled to become read-only on 2026-10-31 and shut down on 2026-11-30.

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

Implementation is planned for five focused days, totaling approximately 30–40 hours after documentation approval:

1. Foundation, contracts, Docker, database, and corpus fixtures
2. Idempotent ingestion, embeddings, Chroma, and retrieval
3. Bounded conversational workflow, OpenAI generation, and citation enforcement
4. Tests, security cases, audit/feedback, evaluation, and observability
5. Tuning, benchmark report, README, and interview demo rehearsal

The detailed checklist lives in [BACKLOG.md](./BACKLOG.md).

## 16. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The project looks like “just another chatbot.” | Lead with ingestion discipline, evidence boundaries, citation enforcement, evaluation, failure behavior, and production migration decisions. |
| Retrieval misses a relevant rule. | Never equate a miss with universal rules silence; evaluate hit@k; allow one controlled rewrite; show corpus scope. |
| The model fabricates citation details. | The model emits only response-local IDs; deterministic code constructs canonical citations from stored metadata. |
| Legacy and Remaster text are mixed. | Allowlist only Player Core and GM Core entries and reject `Legacy Content`. |
| A rules-site update silently changes answers. | Snapshot and hash every source; require an explicit new corpus version and evaluation run before promotion. |
| Content use violates a license or trademark condition. | Keep corpus and code licenses separate; complete attribution and policy review before publishing rules data. |
| Provider latency disrupts live play. | Set timeouts and bounded retries; report failure rather than fabricate; benchmark the full path. |
| Prompt injection appears inside retrieved content. | Treat sources as quoted data, isolate them in prompts, and evaluate adversarial source text. |
| Costs grow during evaluation. | Use fakes for tests, configurable models, bounded tokens, opt-in live runs, and a small golden set. |
| The five-day scope expands. | Freeze the v1 boundary; nice-to-haves start only after acceptance gates pass. |

## 17. Approval gate

Approval of this PRD does not by itself authorize implementation. Implementation may start only after the user explicitly approves:

- this Project Overview / PRD;
- [TECHNICAL_SPEC.md](./TECHNICAL_SPEC.md);
- [BACKLOG.md](./BACKLOG.md); and
- [DECISION_LOG.md](./DECISION_LOG.md).

