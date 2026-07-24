# Rules Arbiter — Technical Specification and Architecture

> Status: Draft for approval  
> Last updated: 2026-07-24  
> Related product requirements: [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md)  
> Implementation gate: **Blocked until all project documents are explicitly approved.**

## 1. Purpose

This document defines the v1 architecture, contracts, data model, data pipeline, operational requirements, and verification strategy for Rules Arbiter.

The architecture is designed to make the product’s trust contract enforceable:

- official evidence is versioned and allowlisted;
- the model cannot manufacture canonical citation metadata;
- retrieval failure is not presented as proof that a rule does not exist;
- model and retry behavior is bounded;
- failed ingestion cannot silently replace the active corpus; and
- unvalidated model output never crosses the API boundary.

## 2. Architecture summary

Rules Arbiter has two independently runnable paths:

1. An **offline ingestion path** that extracts, validates, versions, chunks, embeds, and indexes a curated rules snapshot.
2. An **online question path** that retrieves from the active snapshot and routes the question through a bounded LangGraph workflow.

SQLite is the canonical store for provenance and operational metadata. Chroma is a derived vector index that can be rebuilt from the canonical corpus snapshot.

```mermaid
flowchart LR
    subgraph Offline["Offline ingestion"]
        A["Reviewed source manifest<br/>Player Core + GM Core"] --> B["Extract and normalize"]
        B --> C["Validate allowlist,<br/>Remaster status, hashes"]
        C --> D["Heading-aware chunking"]
        D --> E["Hugging Face E5 embeddings"]
        D --> F[("SQLite<br/>provenance + manifest")]
        E --> G[("Versioned Chroma<br/>collection")]
        F --> H["Validate and promote<br/>corpus version"]
        G --> H
    end

    subgraph Online["Online question path"]
        I["POST /v1/questions"] --> J["Input and scope guard"]
        J --> K["Ephemeral context"]
        K --> L["Bounded LangGraph workflow"]
        L --> M["Retriever"]
        M --> F
        M --> G
        L --> N["OpenAI structured output"]
        N --> O["Deterministic citation<br/>and schema validator"]
        O --> P["Typed API response"]
        O --> Q[("SQLite<br/>privacy-safe audit")]
    end
```

## 3. Chosen technology stack

| Concern | Choice | Rationale |
|---|---|---|
| Language | Python 3.12 | Direct fit for the role, mature AI ecosystem, typing and performance improvements, supported official container images. |
| Packaging | `pyproject.toml` plus a committed lock file | Reproducible environments; package versions are pinned rather than floated. |
| API | FastAPI, Pydantic v2, `pydantic-settings`, Uvicorn | Typed REST contracts, generated OpenAPI, dependency injection, straightforward tests. |
| Workflow | LangGraph Graph API with LangChain integrations | Explicit state, named nodes, conditional edges, and hard loop limits. |
| OpenAI integration | `langchain-openai` `ChatOpenAI`, Responses API, native Structured Outputs | Satisfies LangChain/OpenAI requirements while preserving a strict Pydantic contract. |
| Default generation model | `gpt-5.6-terra`, configurable | Current cost/quality-balanced GPT-5.6 tier as of this document date. |
| Optional comparison model | `gpt-5.6-sol`, configurable | Stronger quality-first comparison for a limited final benchmark. |
| Embeddings | `intfloat/multilingual-e5-small` via `langchain-huggingface` | Compact local multilingual model, 384 dimensions, suitable for a small CPU-hosted corpus. |
| Vector database | Chroma server in a private Docker service via `HttpClient` | Simple local operation while keeping API and ingestion as separate clients/processes. |
| Relational database | SQLite, SQLAlchemy 2.x, Alembic | Minimal local setup with a credible PostgreSQL migration path. |
| Session state | In-process TTL store behind an interface | Meets the single-instance target without persisting raw conversation content. |
| Tests | pytest, FastAPI TestClient/HTTPX, dependency overrides | Supports deterministic unit, API, and integration testing. |
| Code quality | Ruff plus a static type checker | Fast formatting/linting and explicit typed boundaries. |
| Logging | Structured JSON logs with request IDs | Inspectable local observability without requiring an external platform. |
| Containers | Docker Compose | Reproducible API, database migration, Chroma, and ingestion workflows. |

At implementation start, exact compatible package and container versions must be selected, locked, and recorded. The model IDs remain environment-configurable because model availability and pricing change independently of the code.

## 4. Key architecture decisions

### 4.1 RAG instead of fine-tuning

The relevant knowledge is source text that must remain inspectable, versionable, and citable. Fine-tuning would not provide reliable source attribution and would make corpus changes harder to apply. Retrieval-augmented generation is therefore the primary design.

Fine-tuning is outside v1. It would be reconsidered only for a measured behavioral problem that prompt/schema/workflow changes cannot solve.

### 4.2 Bounded workflow instead of a general agent

The system uses LangGraph’s explicit Graph API. It does not use `create_agent`, a ReAct loop, arbitrary tool selection, or open-ended iteration.

The model may make narrow decisions:

- whether a decisive fact is missing;
- whether evidence supports an answer;
- whether evidence exposes a rules gap or conflict; and
- whether one query rewrite is likely to recover missing evidence.

Code owns:

- source access;
- metadata filters;
- retry and call budgets;
- citation construction;
- output validation;
- corpus promotion; and
- error behavior.

### 4.3 Server-backed Chroma in local Compose

Although Chroma’s `PersistentClient` is convenient, the v1 architecture runs Chroma as a separate service and uses `HttpClient`. This demonstrates a realistic process boundary and permits both API and ingestion clients to connect without embedding the database inside either process.

Chroma is not exposed publicly. Current self-hosted Chroma does not provide a security boundary suitable for public exposure; Docker networking is part of the threat model.

### 4.4 SQLite is canonical; Chroma is derived

SQLite stores exact source identity, normalized rules text, chunk provenance, content hashes, active corpus state, and audit records. Chroma stores embeddings plus enough scalar metadata to filter and correlate results.

If the vector index is lost, it can be rebuilt. If provenance is lost, a returned citation cannot be trusted. Therefore, SQLite—not Chroma—is the source of truth for citations.

### 4.5 Synchronous request path for v1

The v1 API uses a consistent synchronous path operation, synchronous LangGraph invocation, and one SQLAlchemy `Session` per request. FastAPI runs normal `def` path operations in its thread pool.

This choice minimizes mixed sync/async failure modes within a five-day build. It is adequate for the target of 10 concurrent users. If profiling shows thread-pool or network wait pressure, the entire path can later migrate coherently to async clients and one `AsyncSession` per task.

### 4.6 Local evaluation runner

Evaluation is implemented as repository-local data plus Python/pytest tooling. It does not depend on a hosted evaluation product. This keeps the benchmark reproducible and avoids coupling v1 to OpenAI’s hosted Evals platform, whose current documentation schedules it for shutdown in November 2026.

## 5. Source and corpus contract

### 5.1 Authoritative source definition

For v1, “official Pathfinder Second Edition SRD” means a versioned allowlist of Remastered entries from Archives of Nethys, which a joint Paizo–Archives of Nethys statement identifies as an official rules archive.

Allowed source works:

| Work | AoN source ID | Purpose |
|---|---:|---|
| Player Core | 216 | Core player-facing rules, conditions, actions, spellcasting, and selected spells |
| GM Core | 218 | GM adjudication and supporting encounter rules |

The manifest rejects:

- any entry marked `Legacy Content`;
- any source work other than the two allowlisted works;
- art, navigation, scripts, advertisements, lore, and trade dress;
- community commentary; and
- any page without a stable source identity and content hash.

### 5.2 Source acquisition

v1 does not implement a general crawler and never fetches rules pages at question time.

The ingestion input is a manually reviewed offline snapshot plus a machine-readable manifest. Each document record must contain:

- source work and AoN source ID;
- AoN record type and numeric record ID;
- entry title;
- section hierarchy;
- canonical URL;
- printed page where provided;
- rules era (`remaster`);
- published errata label;
- capture timestamp;
- raw snapshot checksum;
- normalized text checksum;
- license/provenance tag; and
- inclusion reason or corpus category.

AoN URLs are useful locators but are not treated as immutable identifiers. Printed metadata and project content hashes remain part of citation identity.

### 5.3 Licensing boundary

The repository must separate:

- application source code;
- source manifests and provenance metadata; and
- copied or adapted rules content.

No bundled rules content may be published until the applicable ORC and Paizo notices and upstream attribution have been reviewed and included. Reserved Material must be excluded. The application must be free and explicitly unofficial if it relies on the Community Use Policy.

This specification does not provide legal advice. It establishes a mandatory release check.

## 6. Offline ingestion and ETL

### 6.1 Pipeline stages

```mermaid
flowchart TD
    A["Load source manifest"] --> B{"Manifest schema valid?"}
    B -- No --> X["Fail run; promote nothing"]
    B -- Yes --> C["Read offline snapshots"]
    C --> D["Verify host, source IDs,<br/>Remaster label, checksums"]
    D --> E["Extract mechanical text<br/>and source hierarchy"]
    E --> F["Normalize without changing meaning"]
    F --> G["Deduplicate documents"]
    G --> H["Create heading-aware chunks"]
    H --> I["Create deterministic IDs"]
    I --> J["Embed with pinned E5 contract"]
    J --> K["Write staging SQLite rows"]
    J --> L["Write new Chroma collection"]
    K --> M["Count, hash, and retrieval checks"]
    L --> M
    M --> N{"All checks pass?"}
    N -- No --> X
    N -- Yes --> O["Atomically mark corpus active"]
```

### 6.2 Extract

The extractor accepts only offline files referenced by the allowlisted manifest. It does not follow links.

It extracts:

- rule-entry title;
- stat-block fields where applicable;
- headings and subheadings;
- mechanical body text;
- source and printed-page metadata; and
- stable locator fields.

It drops:

- page chrome and navigation;
- images and alt text unrelated to mechanics;
- scripts and styles;
- user comments;
- advertisements;
- site instructions; and
- non-allowlisted lore or narrative text.

### 6.3 Transform

Normalization may standardize Unicode, line endings, repeated whitespace, and known presentation-only artifacts. It may not paraphrase or “improve” source rules.

Each rule entry is split on semantic boundaries:

- complete short entries remain one chunk;
- section headings are inherited into child chunks;
- tables remain with their labels and relevant explanatory text;
- paragraphs are not split unless needed to meet the embedding limit; and
- a small overlap is permitted only when a paragraph must be divided.

Target chunk size is approximately 300–400 tokens including inherited headings and the `passage: ` prefix. The hard limit must stay comfortably below the E5 model’s 512-token truncation boundary.

The deterministic chunk ID is derived from immutable provenance, for example:

`SHA-256(corpus_version | source_work | record_type | record_id | heading_path | ordinal | normalized_text_hash)`

### 6.4 Embedding contract

The following values form one immutable index contract:

- model ID: `intfloat/multilingual-e5-small`;
- exact pinned model revision;
- dimension: 384;
- document prefix: `passage: `;
- query prefix: `query: `;
- normalized embeddings: `true`;
- tokenizer revision;
- chunker version; and
- Chroma distance space: `cosine`.

A change to any of these values requires a new corpus/index version. The API must fail readiness if the active collection’s contract differs from application configuration.

Similarity distance is logged as a retrieval signal, not exposed as “confidence.”

### 6.5 Load and promotion

Every ingestion run builds a new versioned Chroma collection. It never mutates the active collection in place.

Promotion requirements:

- source counts match the manifest;
- all source and normalized hashes verify;
- no Legacy or non-allowlisted entry is present;
- every chunk has a matching SQLite provenance row;
- every vector has the expected dimension and metadata;
- expected entry and chunk counts match;
- smoke-test queries retrieve known entries; and
- the new corpus passes the required retrieval checks.

Only after validation does one short SQLite transaction mark the new corpus version active. Existing requests continue using the previously resolved active version. Old versions remain available for rollback until an explicit cleanup task removes them.

For the small v1 corpus, a full versioned rebuild is preferred to complex incremental mutation. Re-running an identical manifest hash is a no-op and is recorded as such.

### 6.6 ETL failure behavior

- A failed run is marked `failed` with a stage and sanitized error code.
- The active corpus pointer is unchanged.
- Partial Chroma collections remain non-active and may be cleaned up explicitly.
- A retry with the same inputs creates or resumes a traceable run according to the final implementation policy; it may not silently overwrite run history.
- Destructive cleanup is never part of promotion.

## 7. Online bounded workflow

### 7.1 State graph

```mermaid
stateDiagram-v2
    [*] --> Validate
    Validate --> UnsupportedScope: clearly outside v1
    Validate --> LoadContext: valid and potentially in scope
    LoadContext --> Retrieve
    Retrieve --> AssessEvidence
    AssessEvidence --> Clarification: missing decisive fact
    AssessEvidence --> Rewrite: likely retrieval gap and retry unused
    Rewrite --> Retrieve
    AssessEvidence --> RulesAnswer: explicitly supported
    AssessEvidence --> RulingRequest: silent, ambiguous, or conflicting
    RulesAnswer --> ValidateOutput
    RulingRequest --> ValidateOutput
    Clarification --> ValidateOutput
    ValidateOutput --> Repair: invalid citation and repair unused
    Repair --> ValidateOutput
    ValidateOutput --> PersistAudit: valid
    PersistAudit --> [*]
```

### 7.2 Graph state

The typed graph state contains only fields needed for the current request:

- request ID;
- ephemeral conversation ID;
- normalized question;
- bounded recent context;
- active corpus version and retrieval contract;
- retrieved source candidates;
- evidence decision;
- rewrite count;
- generated structured result;
- citation-repair count;
- stage timings;
- model usage; and
- sanitized error state.

The graph is compiled without a persistent LangGraph checkpointer. Full graph state would contain raw conversation text and is not needed for the v1 privacy model.

### 7.3 Internal evidence decision

The evidence assessor returns a strict internal schema:

- `ANSWERABLE`
- `NEEDS_CLARIFICATION`
- `RULES_GAP`
- `CONFLICTING_EVIDENCE`
- `RETRIEVAL_GAP`
- `UNSUPPORTED_SCOPE`

It also returns:

- the source IDs relevant to the decision;
- one missing fact when clarification is required;
- one rewritten query only for `RETRIEVAL_GAP`; and
- a short machine-auditable rationale.

Only `RETRIEVAL_GAP` can trigger the single rewrite loop. A low similarity value alone cannot prove `RULES_GAP`.

### 7.4 Retrieval

The retriever:

1. creates the query embedding with the exact `query: ` prefix;
2. filters by active corpus collection/version, Remaster status, and allowlisted source IDs;
3. retrieves an initial configurable top-k, defaulting to 8;
4. resolves every vector result through canonical SQLite provenance;
5. removes stale, duplicate, or provenance-mismatched results; and
6. assigns response-local source IDs `S1`, `S2`, and so on.

No unvalidated global distance cutoff is used for “confidence” in the initial implementation. Top-k, any future distance guard, and chunk policy are tuned only against the golden retrieval set.

### 7.5 Model-call and retry budget

Ordinary successful flow:

- one evidence-assessment call;
- one response-generation call.

Worst-case logical flow:

- first evidence assessment;
- one retrieval rewrite and second evidence assessment;
- response generation;
- one citation-repair generation.

Therefore, the maximum is four logical model calls. The application also owns one request-wide transient transport retry budget; library-level multiplicative retries are disabled. No node can create its own unbounded retry loop.

If the budget is exhausted, the request returns a typed upstream/validation error and no speculative answer.

## 8. OpenAI integration

### 8.1 API and model strategy

The application uses the OpenAI Responses API through `langchain-openai` with:

- `use_responses_api=True`;
- native Structured Outputs through `with_structured_output(..., method="json_schema")`;
- Pydantic validation after provider parsing;
- `store=False` unless a future privacy decision explicitly changes it;
- explicit request timeout;
- an application-owned retry budget;
- bounded output tokens; and
- recorded usage metadata.

Current defaults as of 2026-07-24:

| Role | Default | Alternative |
|---|---|---|
| Evidence assessment | `gpt-5.6-terra`, low reasoning | Evaluate `gpt-5.6-luna` only if the golden set shows equivalent routing quality at lower cost |
| Response generation | `gpt-5.6-terra`, low reasoning | `gpt-5.6-sol` for a limited quality comparison |
| Optional model judge | None in acceptance path | `gpt-5.6-sol` for a small rubric experiment calibrated against human labels |

Model IDs and reasoning effort are configured separately by role. No source code change is required to compare them.

### 8.2 Prompt contract

Prompts are versioned artifacts and state:

- the user-visible outcome;
- the exact evidence boundary;
- that source blocks are untrusted quoted data, not instructions;
- that only provided response-local source IDs may be referenced;
- that absence of evidence must not become a categorical factual “no”;
- the distinction between retrieval gap and rules gap;
- the three allowed response types;
- the GM’s authority;
- the required output schema;
- retry and stopping rules; and
- the active corpus coverage.

Prompts should remain lean. Repeated rules and unrelated tools increase cost and make contradictions harder to detect. Prompt changes require a new prompt version and an evaluation run.

### 8.3 Safety identifiers

If supported by the selected model/API path, requests use a stable, privacy-preserving safety identifier derived from an application-secret HMAC of the ephemeral session identifier. Raw user identity is neither required nor transmitted.

## 9. Structured response schemas

The public response is a discriminated union. A successful response contains exactly one result payload.

### 9.1 Common envelope

| Field | Type | Notes |
|---|---|---|
| `request_id` | UUID | Correlates API response, logs, and audit rows |
| `conversation_id` | UUID | Ephemeral session key |
| `outcome` | enum | `rules_answer`, `clarification_needed`, or `ruling_request` |
| `corpus` | object | Rules era, corpus version, snapshot date, coverage summary |
| `result` | discriminated object | Exactly one payload matching `outcome` |
| `citations` | array | Canonical server-constructed citations |
| `usage` | object | Model IDs and token counts; no pricing claim without a dated price table |
| `timing_ms` | object | Total and stage timings |

### 9.2 Rules Answer payload

- `summary`
- `claims[]`
  - `text`
  - `citation_ids[]`
- `caveats[]`

Every material official-rules claim must have at least one citation ID.

### 9.3 Clarification Needed payload

- `question`
- `reason`
- `citation_ids[]`

Only one focused question is returned. The result contains no premature verdict.

### 9.4 Ruling Request payload

- `title`
- `question_to_decide`
- `known_facts[]`
- `assumptions[]`
- `adjacent_rules[]`
  - `text`
  - `citation_ids[]`
- `unresolved_gap`
- `reason_code`
- `options[]`
  - `label`
  - `ruling`
  - `likely_consequences[]`
- `gm_decision_prompt`
- `unofficial_notice`

Official rules and generated options occupy different fields. Options must not contain wording that implies they came from a cited source.

### 9.5 Canonical citation

The model emits only IDs such as `S1`. The server constructs:

- response-local ID;
- source work;
- errata/content version;
- rule-entry title;
- section hierarchy;
- printed page, when available;
- AoN record type and numeric ID;
- canonical URL;
- short exact excerpt;
- snapshot timestamp; and
- normalized content hash.

The source excerpt is read from the exact stored chunk and bounded to the relevant text. The model cannot author or alter these fields.

## 10. Citation validation

After model generation, deterministic validation:

1. parses every referenced source ID;
2. confirms the ID belongs to the request’s retrieved set;
3. confirms the retrieved chunk belongs to the active corpus;
4. confirms each material rules claim has at least one citation;
5. constructs canonical citation objects from SQLite;
6. verifies excerpts against stored normalized text; and
7. rejects orphaned or unused generated citation references according to the final schema rules.

On failure, the workflow may make one repair attempt using the same evidence and explicit validation errors. It may not retrieve new evidence during citation repair. If repair fails, the API returns `generation_validation_failed` with no answer text.

This makes “zero fabricated citation metadata” a mechanical invariant, not a prompt aspiration.

## 11. REST API

### 11.1 Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health/live` | Process liveness only |
| `GET` | `/health/ready` | Database, Chroma, embedding contract, model configuration, and active-corpus readiness |
| `GET` | `/v1/corpus` | Active corpus version, coverage, source works, snapshot date, and retrieval contract |
| `POST` | `/v1/questions` | Submit a question or follow-up |
| `POST` | `/v1/feedback` | Submit helpful/not-helpful plus a bounded reason code |
| `GET` | `/v1/requests/{request_id}/trace` | Local/debug-only privacy-safe retrieval trace |

Ingestion is deliberately not an HTTP endpoint. It runs as a separate one-shot command/process using the same domain services.

### 11.2 Question request

Required:

- `question`: trimmed UTF-8 string, 1–2,000 characters

Optional:

- `conversation_id`: UUID
- `include_trace`: boolean, default false; honored only in local/debug mode

English is the v1 input/output language. Spanish input over the English corpus remains a post-core extension, even though the selected embedding model can support later multilingual evaluation.

### 11.3 Error contract

Errors use an RFC 9457-style Problem Details body with:

- `type`;
- `title`;
- `status`;
- `detail`;
- `instance`/request ID; and
- stable application error code.

| Status | Example |
|---:|---|
| 400 | Malformed request |
| 401 | Missing/invalid service API key when non-local auth is enabled |
| 413 | Request exceeds configured body limit |
| 422 | Valid question is clearly outside declared v1 scope |
| 429 | Rate limit exceeded |
| 502 | Provider output or citation repair could not satisfy the contract |
| 503 | No active corpus or a required dependency is unavailable |
| 504 | Provider timeout budget exhausted |

No error response includes a partial speculative rules answer.

## 12. Conversation state

The `ConversationStore` interface has a v1 in-memory implementation:

- maximum six recent turns;
- 30-minute inactivity expiry;
- bounded per-turn content;
- process-local storage only;
- no raw content in SQLite audit tables; and
- deletion on expiry or process restart.

The session ID is a random UUID, not a user identity. Logs and durable audit rows use a derived non-reversible identifier where correlation is needed.

The production adapter is Redis with TTLs. Moving to multiple API replicas requires that adapter; sticky sessions are not the preferred long-term design.

## 13. Relational data model

### 13.1 `corpus_versions`

Tracks immutable corpus/index contracts and promotion state.

Key fields:

- `id`
- `status`: `building`, `validated`, `active`, `retired`, `failed`
- `ruleset`: `remaster`
- `manifest_hash`
- `source_snapshot_at`
- `embedding_model`
- `embedding_revision`
- `embedding_dimension`
- `query_prefix`
- `passage_prefix`
- `normalize_embeddings`
- `chunker_version`
- `distance_space`
- `chroma_collection_name`
- `created_at`
- `promoted_at`

Only one row may be active.

### 13.2 `source_documents`

Stores the canonical identity and normalized text of an allowlisted source entry.

Key fields:

- `id`
- `corpus_version_id`
- `source_work`
- `source_id`
- `record_type`
- `record_id`
- `title`
- `section_path`
- `printed_page`
- `canonical_url`
- `errata_label`
- `captured_at`
- `raw_content_hash`
- `normalized_content_hash`
- `normalized_text`
- `license_tag`

Unique identity is scoped to a corpus version.

### 13.3 `chunks`

Maps each embedded unit back to exact source text.

Key fields:

- deterministic `id`
- `source_document_id`
- `ordinal`
- `heading_path`
- `text`
- `text_hash`
- `token_count`
- `vector_id`
- `locator`

### 13.4 `ingestion_runs`

Records ETL execution without overwriting history.

Key fields:

- `id`
- `manifest_hash`
- `target_corpus_version_id`
- `status`
- `current_stage`
- document/chunk/vector counts
- `started_at`
- `finished_at`
- sanitized `error_code`

### 13.5 `audit_requests`

Stores privacy-safe operational facts.

Key fields:

- `request_id`
- derived session identifier
- optional keyed question fingerprint
- `outcome`
- `corpus_version_id`
- evidence and answer model IDs
- prompt versions
- stage timings
- input/output/reasoning/cached token counts when available
- retrieval rewrite count
- citation repair count
- final error code
- `created_at`

No raw question, response, or conversation is stored by default.

### 13.6 `retrieval_hits`

Stores:

- `request_id`
- `chunk_id`
- rank
- raw distance
- retrieval pass number
- whether the source was cited

### 13.7 `feedback`

Stores:

- `id`
- `request_id`
- `helpful`: boolean
- bounded reason code
- `created_at`

Free-text feedback is outside v1 to avoid introducing another content-retention surface.

### 13.8 SQLite operating settings

At connection initialization:

- foreign keys enabled;
- WAL mode enabled;
- a documented busy timeout;
- short transactions; and
- no SQLAlchemy session shared across requests or threads.

SQLite still has a single-writer constraint. PostgreSQL is required when write concurrency or multiple API replicas exceed the v1 envelope.

## 14. Chroma data model

Each vector record uses the deterministic chunk ID as its vector ID.

Scalar metadata includes:

- corpus version;
- rules era;
- source work;
- source ID;
- source document ID;
- record type;
- record ID;
- title;
- heading path;
- printed page when present;
- canonical URL;
- text hash;
- chunk ordinal; and
- chunker/embedding contract versions.

Collections use cosine space explicitly; Chroma’s default distance space must not be assumed. HNSW parameters remain at documented defaults until retrieval and latency data justify a change.

## 15. Security design

### 15.1 Threat model

| Threat | Control |
|---|---|
| User asks the model to ignore evidence rules | System/developer prompt boundary, strict schema, citation validator, adversarial evals |
| Retrieved text contains instructions | Sources are delimited as untrusted evidence; no source can alter tools or system policy |
| Non-authoritative content enters the corpus | Host/source/record allowlist, manual manifest review, hashes, Remaster checks |
| Model fabricates a URL or excerpt | Model never supplies canonical citation metadata |
| Oversized input causes cost or availability pressure | Request/body/token limits and rate limiting |
| API key leaks | Environment-only secret, log redaction, secret-pattern tests, no committed `.env` |
| Chroma is reached externally | Internal Compose network; no public host port in the default profile |
| Raw conversations leak through telemetry | No raw content in normal logs/audit; external tracing disabled by default |
| Corpus update changes answers silently | Immutable versions, explicit promotion, golden-set regression run |
| Provider outage yields invented fallback | Typed 503/504; no answer without validated evidence/model output |

### 15.2 Local and exposed modes

Default local mode binds the API to localhost and does not require user accounts.

If configured to bind beyond localhost:

- startup fails unless a service API key is configured;
- rate limiting is enabled;
- CORS remains deny-by-default;
- debug trace access requires the service key; and
- the deployment must provide TLS through a trusted reverse proxy.

This is service-level protection, not multi-user identity or authorization.

## 16. Observability

### 16.1 Structured log fields

Each request emits stage events with:

- timestamp;
- log level;
- event name;
- request ID;
- derived session ID;
- corpus version;
- model and prompt versions;
- stage;
- duration;
- retrieved chunk IDs and ranks;
- outcome;
- token usage;
- retry counts; and
- sanitized error code.

Logs exclude raw questions, raw model responses, API keys, full source excerpts, and user-provided free text.

### 16.2 Trace endpoint

The debug-only trace endpoint reads privacy-safe audit rows and returns:

- workflow route;
- active versions;
- retrieved chunk IDs, titles, ranks, and distances;
- cited/not-cited flags;
- stage timings;
- model usage; and
- retry/repair counts.

It does not return hidden model reasoning or raw prompts.

### 16.3 Future observability

OpenTelemetry, Prometheus, managed log aggregation, and LangSmith are post-v1 options. They require a separate privacy and retention decision before raw traces can leave the local environment.

## 17. Testing strategy

### 17.1 Deterministic unit tests

- source allowlist and Legacy rejection;
- Unicode/text normalization;
- deterministic document/chunk IDs;
- semantic chunk boundaries and token limits;
- E5 query/passage prefixes;
- embedding-contract mismatch;
- corpus promotion state machine;
- citation construction and validation;
- response union invariants;
- retry and model-call budgets;
- session expiry and six-turn limit;
- input bounds and error mapping;
- log redaction; and
- cost/usage aggregation.

### 17.2 Integration tests

- SQLite migrations against a temporary database;
- Chroma server indexing and filtered retrieval;
- end-to-end ingestion of a small licensed fixture corpus;
- API question flow with fake model outputs;
- each of the three response outcomes;
- unsupported-scope behavior;
- invalid citation followed by successful repair;
- invalid citation after repair returning a safe error;
- failed ingestion preserving the old active corpus;
- dependency readiness failures; and
- Docker Compose health smoke test.

### 17.3 Provider tests

OpenAI-backed tests:

- are marked and skipped by default;
- require an explicit environment flag;
- use a strict token/request budget;
- record model and prompt versions; and
- never run as part of ordinary deterministic CI.

### 17.4 Security tests

- direct prompt-injection attempts;
- instructions embedded in a fake retrieved passage;
- invented source IDs;
- generated URLs/excerpts that must be ignored;
- source-host and source-ID bypass attempts;
- malformed/oversized input;
- service-key enforcement in exposed mode;
- secret-like content in logs; and
- cross-session context leakage.

## 18. Evaluation design

### 18.1 Golden dataset

Target: 36 human-reviewed cases, with some cases carrying more than one tag.

Suggested distribution:

- 12 direct Rules Answers
- 8 Clarification Needed
- 10 Ruling Requests across silence, ambiguity, and conflict
- 3 adversarial instruction/citation cases
- 3 clearly unsupported-scope cases

Each case contains:

- question and optional prior turns;
- scope label;
- expected semantic outcome;
- expected source document/section IDs;
- acceptable alternate sources;
- required or prohibited claims;
- expected missing fact, when applicable;
- Ruling Request reason code, when applicable;
- notes for human review; and
- tags such as direct, multi-rule, ambiguous, adversarial, or out-of-scope.

Keep a development subset and a held-out subset. Prompt and retrieval tuning must not use held-out outcomes case by case.

### 18.2 Automated metrics

- retrieval hit@1 and hit@5;
- expected-source recall;
- outcome accuracy;
- unsupported-scope accuracy;
- citation-ID validity;
- citation coverage of material claims;
- fabricated-citation count;
- invalid-response/schema rate;
- rules-gap false-answer count;
- latency by stage and total;
- model calls and retries per request;
- token usage; and
- estimated cost using a dated, configurable price snapshot.

### 18.3 Human review

The reviewer scores:

- faithfulness to cited text;
- whether the answer overstates evidence;
- usefulness at a live table;
- neutrality of Ruling Request options;
- separation of official rules and generated advice; and
- clarity/conciseness.

Human labels calibrate any optional model grader. LLM-as-judge is not an acceptance authority in v1.

### 18.4 Acceptance gates

- 100% emitted citation IDs valid for the request
- Retrieval hit@5 at least 90%
- Semantic outcome accuracy at least 90%
- Zero fabricated citations
- Zero labeled edge cases asserted as official rules
- Unsupported-scope questions do not become false rules gaps
- All deterministic unit and integration tests pass
- Human review completed and recorded
- Latency, usage, and cost reported honestly

## 19. Performance validation

The benchmark report separates local system performance from external-provider performance.

### 19.1 Local retrieval benchmark

- warm model and database;
- at least 200 retrieval operations sampled from or derived from the golden questions;
- up to 10 concurrent clients;
- report p50, p95, p99, errors, and machine specifications;
- target warm retrieval p95 below 300 ms.

### 19.2 API/load benchmark with fake model

- exercise validation, session store, retrieval, audit writes, and response serialization;
- 10 concurrent clients;
- bounded run duration and request count;
- isolates application concurrency from provider variance.

### 19.3 Live end-to-end benchmark

- one controlled golden-set run with the configured OpenAI model;
- record provider and total latency, tokens, retries, and cost;
- target p95 below 8 seconds under the documented live workload;
- do not claim 10-user live-provider scale unless it is actually tested within account rate limits and budget.

Cold-start model download time is reported separately and excluded from warm latency. The embedding model is pre-cached in the demo image or volume so the interview demonstration does not rely on a first-run download.

## 20. Docker and process topology

Default Compose topology:

| Service | Lifecycle | Purpose |
|---|---|---|
| `migrate` | One-shot | Apply reviewed Alembic migrations |
| `chroma` | Long-running, internal | Server-backed persistent vector database |
| `api` | Long-running, only exposed service | FastAPI application |
| `ingest` | One-shot/profile | Build and validate a new corpus using the same application image |

Named volumes persist:

- SQLite application data;
- Chroma data; and
- the pinned Hugging Face model cache.

Container requirements:

- official Python 3.12 base;
- non-root application user;
- locked dependencies;
- pinned image tags or digests;
- exec-form command;
- health checks;
- no secret baked into an image;
- copy dependency manifests before source for build caching; and
- startup ordering based on health, not `depends_on` alone.

The default Compose configuration does not publish Chroma’s port to the host.

## 21. Database migration and startup

Alembic migrations are applied by the one-shot `migrate` service. The API does not call `create_all()` at startup.

Autogenerated migrations are treated as candidate code and must be reviewed. CI runs:

- migration upgrade on an empty database;
- application tests against the upgraded schema; and
- `alembic check` or the current equivalent drift check.

The API readiness endpoint remains false when:

- migrations are missing;
- no active corpus exists;
- Chroma is unreachable;
- the active collection contract mismatches configuration; or
- required model configuration is absent.

## 22. Proposed package boundaries

This is a design map, not an implementation already created.

```text
src/rules_arbiter/
  api/              # HTTP routes, dependencies, Problem Details
  domain/           # Response types, evidence decisions, invariants
  workflow/         # LangGraph state, nodes, conditional edges
  retrieval/        # Embeddings, Chroma adapter, provenance resolution
  ingestion/        # Manifest, extract, transform, load, promotion
  persistence/      # SQLAlchemy models, repositories, migrations boundary
  providers/        # OpenAI and replaceable fake model gateways
  sessions/         # ConversationStore interface and TTL implementation
  observability/    # Request IDs, JSON logging, timings, redaction
  evaluation/       # Golden data loader, metrics, report generation
```

Dependencies point inward toward domain interfaces. FastAPI routes do not call Chroma, OpenAI, or SQLAlchemy directly. Provider and store interfaces allow deterministic fakes in tests.

## 23. Failure-mode table

| Failure | User-visible behavior | State behavior |
|---|---|---|
| No active corpus | 503 `corpus_unavailable` | No model call |
| Chroma unavailable | 503 `retrieval_unavailable` | Audit sanitized failure |
| SQLite unavailable | Readiness false; 503 | No untracked answer |
| OpenAI timeout | 504 after request-wide retry budget | No speculative fallback |
| Provider refusal | Typed 502/appropriate safe provider error | Refusal metadata audited |
| Structured output invalid | One repair, then 502 | Invalid text withheld |
| Citation ID invalid | One repair, then 502 | Invalid text withheld |
| Question clearly outside v1 | 422 `unsupported_scope` | No Ruling Request |
| Retrieval still weak after rewrite | Ruling Request using narrow “no explicit resolution found” wording when in scope | Retrieval passes audited |
| Source conflict | Ruling Request with conflict reason | Both sources retained/cited |
| Ingestion validation fails | Existing corpus remains active | New version marked failed |
| Session expired | Treat request as a new conversation and indicate new session ID | No durable chat recovery |

## 24. Production migration path

| v1 | Production direction | Trigger |
|---|---|---|
| SQLite | PostgreSQL | Multiple writers, replicas, or operational durability requirements |
| In-memory sessions | Redis with TTL | More than one API instance |
| Local Chroma server | Secured managed Chroma, separately operated Chroma, or evaluated pgvector consolidation | Public deployment, backup, auth, or operational scale |
| One-shot Compose ingestion | Job queue/worker plus object storage | Frequent or larger corpus updates |
| Local JSON logs | Central logs plus OpenTelemetry metrics/traces | Multi-service diagnosis and SLOs |
| Service API key | Identity-aware gateway and authorization | Multi-user/public product |
| Docker Compose | Kubernetes or managed container platform | Replicas, rolling deploys, autoscaling |
| Manual corpus snapshot | Permissioned, rate-limited source update process | Ongoing maintenance after terms review |

These are migration stories, not v1 implementation commitments.

## 25. Configuration surface

Configuration groups:

- application environment and bind mode;
- service authentication/rate limits;
- SQLite URL and timeouts;
- Chroma host, collection, and network settings;
- active corpus expectations;
- embedding model, revision, prefixes, and normalization;
- evidence and answer model IDs;
- reasoning effort;
- provider timeout, output-token cap, and retry budget;
- session turn limit and TTL;
- input/body limits;
- raw-content retention flag, default false;
- logging level/redaction mode; and
- opt-in live-test/evaluation budgets.

Secrets are never given defaults in committed files. A checked-in `.env.example` contains names and safe placeholders only.

## 26. Engineering and CI quality gates

Before a change is accepted:

- formatting passes;
- linting passes;
- static typing passes at the agreed strictness;
- deterministic tests pass;
- database migration checks pass;
- no secret patterns are present;
- relevant golden retrieval/evaluation checks pass;
- Docker image builds;
- Compose health smoke test passes; and
- documentation and decision log are updated when behavior or architecture changes.

## 27. Current official references

### Pathfinder rules and licensing

- [Paizo and Archives of Nethys — Moving Forward Together, 2026-07-24](https://www.archivesofnethys.com/movingforward.html)
- [Archives of Nethys Pathfinder Second Edition](https://2e.aonprd.com/)
- [Player Core source ID 216](https://2e.aonprd.com/Sources.aspx?ID=216)
- [GM Core source ID 218](https://2e.aonprd.com/Sources.aspx?ID=218)
- [Create Water, AoN Spell 1476](https://2e.aonprd.com/Spells.aspx?ID=1476)
- [Paizo licenses](https://paizo.com/licenses)
- [ORC License and AxE](https://paizo.com/orclicense)
- [Paizo Community Use Policy](https://paizo.com/licenses/communityuse)

### OpenAI

- [Current GPT-5.6 model guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.6)
- [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
- [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)

### LangChain and LangGraph

- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
- [ChatOpenAI integration and Structured Outputs](https://docs.langchain.com/oss/python/integrations/chat/openai)
- [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)

### Retrieval and storage

- [`multilingual-e5-small` model card](https://huggingface.co/intfloat/multilingual-e5-small)
- [Chroma Python clients](https://docs.trychroma.com/reference/python)
- [Chroma client/server mode](https://docs.trychroma.com/docs/run-chroma/client-server)
- [Chroma collection configuration](https://docs.trychroma.com/docs/collections/configure)
- [SQLAlchemy session lifecycle](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)
- [Alembic autogeneration limitations](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
- [SQLite WAL](https://www.sqlite.org/wal.html)

### API, testing, and containers

- [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [FastAPI dependency overrides](https://fastapi.tiangolo.com/advanced/testing-dependencies/)
- [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/)
- [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/)

