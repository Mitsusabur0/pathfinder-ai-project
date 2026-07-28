# Rules Arbiter — Technical Specification and Architecture

> Status: Approved<br>
> Last updated: 2026-07-28<br>
> Approved by the user on 2026-07-28.
> Related product requirements: [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md)  
> Implementation gate: **Cleared by explicit user approval on 2026-07-28.**

## 1. Purpose

This document defines the v1 application architecture, corpus-preparation pipeline, contracts, operational requirements, and verification strategy for Rules Arbiter.

The architecture is designed to make the product’s trust contract enforceable:

- official evidence comes only from the declared source;
- the model cannot manufacture canonical citation metadata;
- retrieval failure is not presented as proof that a rule does not exist;
- model and retry behavior is bounded;
- failed corpus builds cannot replace the last validated snapshot; and
- unvalidated model output never crosses the API boundary.

## 2. Architecture summary

Rules Arbiter has two independently runnable paths:

1. An **offline preparation path** that inspects the PDF, performs three complementary extraction passes, reconciles them into reviewable canonical elements, builds retrieval units, validates a staged snapshot, and can activate it on the private development channel.
2. An **online question path** that pins the configured channel's immutable snapshot, performs hybrid retrieval, and routes the question through a bounded LangGraph workflow. Final release-channel promotion is a separate end-to-end acceptance action.

SQLite is the canonical store for source text, geometry, hierarchy, licensing classification, citations, versions, and operational metadata. SQLite FTS5 and Chroma are derived retrieval indexes; neither can overrule the canonical records.

```mermaid
flowchart LR
    subgraph Offline["Offline preparation"]
        A["Official GM Core PDF<br/>read-only local input"] --> B["pypdf preflight<br/>outline + page labels"]
        A --> C["pdfplumber native layer<br/>glyphs + geometry"]
        A --> D["Docling layout proposal<br/>order + tables + types"]
        B --> E["Reconcile, classify,<br/>review, and chunk"]
        C --> E
        D --> E
        E --> F[("SQLite<br/>canonical snapshot + FTS5")]
        E --> G[("Versioned Chroma<br/>derived dense index")]
        F --> H["Validate and atomically activate<br/>private development snapshot"]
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
| Native PDF structure | `pypdf` | Independently reads metadata, page labels, outlines, destinations, annotations, and safety-relevant catalog entries. |
| Canonical glyph layer | `pdfplumber` | Preserves native characters, fonts, bounding boxes, lines, and table candidates from this machine-generated PDF. |
| Layout proposal | Docling standard PDF pipeline, local only | Proposes reading order, element types, and table structures; every accepted element is reconciled to native glyphs. |
| Embeddings | Pinned local model selected without test leakage | Start with `intfloat/multilingual-e5-small` as the CPU baseline; compare optional `Qwen/Qwen3-Embedding-0.6B` on the selection split, then accept the frozen winner once on sealed data. |
| Lexical retrieval | SQLite FTS5 with BM25 | Preserves exact game terms, names, numbers, and phrases without another service. |
| Vector database | Chroma server in a private Docker service via `HttpClient` | Stores derived dense vectors in one immutable collection per corpus snapshot. |
| Relational database | SQLite, SQLAlchemy 2.x, Alembic | Minimal local setup with a credible PostgreSQL migration path. |
| Session state | In-process TTL store behind an interface | Meets the single-instance target without persisting raw conversation content. |
| Tests | pytest, FastAPI TestClient/HTTPX, dependency overrides | Supports deterministic unit, API, and integration testing. |
| Code quality | Ruff plus a static type checker | Fast formatting/linting and explicit typed boundaries. |
| Logging | Structured JSON logs with request IDs | Inspectable local observability without requiring an external platform. |
| Containers | Docker Compose | Reproducible API, migration, private Chroma, and an opt-in one-shot `prepare` profile. |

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

- enforcement of the declared evidence-source boundary at runtime;
- retry and call budgets;
- citation construction;
- output validation;
- data-preparation integration only after that design is approved; and
- error behavior.

### 4.3 Server-backed Chroma in local Compose

Although Chroma’s `PersistentClient` is convenient, the v1 architecture runs Chroma as a separate service and uses `HttpClient`. Both the one-shot preparation job and the API use this boundary. The preparation job always writes a new collection and never reloads the active collection in place.

Chroma is not exposed publicly. Current self-hosted Chroma does not provide a security boundary suitable for public exposure; Docker networking is part of the threat model.

### 4.4 SQLite is canonical; Chroma is derived

SQLite stores the source identity, native and canonical text, page geometry, hierarchy, correction overlays, content and release classifications, retrieval units, corpus manifests, transactional development/release channel pointers, and audit records. Its FTS5 index and Chroma both derive from the same immutable retrieval-unit rows.

If Chroma is lost, it is rebuilt from SQLite with the pinned embedding contract. If provenance is lost, a citation is not trustworthy. Canonical citations therefore resolve only through SQLite, never through Chroma or model output.

### 4.5 Synchronous request path for v1

The v1 API uses a consistent synchronous path operation, synchronous LangGraph invocation, and one SQLAlchemy `Session` per request. FastAPI runs normal `def` path operations in its thread pool.

This choice minimizes mixed sync/async failure modes within the bounded v1 build. It is adequate for the target of 10 concurrent users. If profiling shows thread-pool or network wait pressure, the entire path can later migrate coherently to async clients and one `AsyncSession` per task.

### 4.6 Local evaluation runner

Evaluation is implemented as repository-local data plus Python/pytest tooling. It does not depend on a hosted evaluation product. This keeps the benchmark reproducible and avoids coupling v1 to OpenAI’s hosted Evals platform, whose current documentation schedules it for shutdown in November 2026.

## 5. Source and corpus contract

### 5.1 Authoritative source definition

For v1, the sole authoritative rules-data source is the official PDF edition of *Pathfinder Second Edition GM Core*, stored locally as [Pathfinder 2e GM Core.pdf](../Pathfinder%202e%20GM%20Core.pdf).

Allowed source works:

| Work | Format | Purpose |
|---|---|---|
| Pathfinder Second Edition GM Core | Official PDF | GM adjudication, running and building games, subsystems, and GM-facing treasure rules |

No other publication, website, model memory, or community material is v1 rules evidence.

### 5.2 Validated source baseline

The preparation manifest pins the exact local input. The file inspected on 2026-07-28 has:

| Property | Validated value |
|---|---|
| Byte length | `16,518,018` |
| SHA-256 | `8D1D540E6E649277342CBB1B09D22F8609302A94D4DEA6A2BDA65179D4C3276E` |
| PDF version | 1.6 |
| Physical pages | 338: cover, printed pages 1–336, back cover |
| Page-label rule | Printed page `N` is 1-based viewer page `N+1` |
| Outline | 489 resolving bookmarks, maximum depth 5, targeting 235 distinct pages |
| Page links | No named destinations and no link annotations |
| Semantic tags | No PDF structure tree; authored reading order is unavailable |
| Native text | About 1.44 million characters; every page has some native text, but the visible chapter titles on printed pages 62, 182, and 218 are absent from it |
| Exact overlaps | An independent PDF.js raw-layout pilot found 626 same-text/same-box duplicate text items across 337 pages; printed pages 142, 144, and 174 contain 92, 9, and 30 respectively |
| Active content | One inert JavaScript comment marker; no OpenAction, forms, XFA, signatures, or attachments |

These values are preflight expectations for this source revision, not assumptions to apply to a replacement PDF. A byte change creates a new source revision and requires a full staged rebuild and review. The source file is mounted read-only and is never rewritten, repaired, or committed.

The outline is valuable authored navigation, but it is not exact geometry: its destinations are coarse page-view anchors, its order has a few reversals, and some titles contain typographical errors. The printed glossary/index is not hyperlinked in this file. Both are reconciled with visible headings and page geometry before becoming metadata.

### 5.3 Licensing boundary

The project must separate:

- application source code;
- a private working corpus containing local source-derived artifacts; and
- any separately reviewed ORC release corpus.

By default, only code, schemas, synthetic fixtures, and a bring-your-own-PDF preparation command are publishable. The PDF, raw extraction, canonical rules text, page crops, SQLite/Chroma data, embeddings, golden passages, and source-derived reports remain in ignored local volumes.

Every extracted element has a release classification: `licensed_material`, `reserved_material`, `mixed_requires_review`, or `notice_only`. Only reviewed `licensed_material` may enter a distributable corpus or leave the machine for a remote model. Reviewed `notice_only` content may be copied only to required legal/attribution surfaces and is never indexed as evidence or included in model context. Unknown and mixed content fail closed. A release additionally requires the complete source-requested attribution, project ORC notice, Reserved Material declaration, any applicable Community Use notice, and a scan of every release surface. Current Paizo terms leave enough ambiguity around AI use that remote transmission and public operation require qualified review or written clarification before they are enabled.

This specification does not provide legal advice. It establishes a mandatory release check.

## 6. Offline corpus preparation

### 6.1 Non-negotiable properties

The preparation path is local, deterministic, resumable, reviewable, and unable to mutate an active snapshot. It does not use an LLM or VLM to rewrite official text. Every answerable unit must trace through stable element IDs to native page glyphs, reviewed table cells, or an explicitly human-verified transcription anchored to a page region.

The pipeline retains immutable raw parser outputs and layers canonical corrections over them. It never makes an opaque corrected Markdown file the source of truth.

### 6.2 Why three extraction passes are required

| Pass | Responsibility | Authority boundary |
|---|---|---|
| `pypdf` native-structure pass | Hash/metadata checks, encryption and action inspection, page labels, recursive outline, destinations, annotations | Authoritative for PDF catalog/navigation facts; not used for reading order |
| `pdfplumber` native-layout pass | Characters, words, fonts, lines, rectangles, exact text, and bounding boxes | Canonical character source for prose and table cells |
| Docling layout pass | Candidate reading order, headings, lists, pictures, tables, and content grouping | A proposal only; accepted text must map back to native characters |

This choice was tested against columns, real sidebars, compound tables, art-wrapped text, item stat blocks, dense catalog tables, chapter dividers, duplicate-heavy pages, control-character anomalies, and a mid-page section transition. The pdfplumber pilot preserved all 367 action tokens with the expected per-kind counts and produced no replacement characters. A Docling 2.115.0 pilot correctly found many headings and simple tables, but also included navigation furniture, misclassified some list continuations as headings, normalized punctuation, and missed two compound tables on printed page 53. It is therefore useful structure evidence but cannot be canonical text by itself.

Plain `pdftotext` is rejected because the pilot truncated action tokens and merged unrelated table rows. PyMuPDF/MuPDF is not part of the default implementation because its AGPL/commercial licensing is unnecessary when permissively licensed components meet the need; pilot output from it is comparison evidence only.

### 6.3 Pipeline stages

```mermaid
flowchart TD
    A["Read reviewed source manifest"] --> B{"Hash, size, PDF safety,<br/>page, and outline checks pass?"}
    B -- No --> X["Fail run; preserve report;<br/>activate nothing"]
    B -- Yes --> C["Run pypdf, pdfplumber,<br/>and local Docling passes"]
    C --> D["Remove/demote repeated furniture<br/>and exact overlapping glyphs"]
    D --> E["Reconcile outline, visible headings,<br/>layout items, tables, and reading order"]
    E --> F["Apply reviewed correction overlays<br/>and content/release classifications"]
    F --> G["Build semantic parent elements<br/>and retrieval child units"]
    G --> H["Write staging SQLite snapshot<br/>and FTS5 index"]
    G --> I["Embed with pinned contract<br/>into a new Chroma collection"]
    H --> J["Extraction, license, count,<br/>hash, and retrieval gates"]
    I --> J
    J -- Fail --> X
    J -- Pass --> K["Atomically set private development<br/>channel in one SQLite transaction"]
```

The stages are:

1. **Preflight.** Verify the reviewed manifest, exact source hash, byte length, page count/labels, outline resolution, encryption/permissions, annotations, attachments, and active actions. Never execute embedded JavaScript, launch actions, or external references.
2. **Extract.** Save lossless native glyph/geometry output, raw navigation output, and Docling JSON with versions and complete options. OCR, remote services, external plugins, picture description, and VLM extraction are off.
3. **Reconcile.** Cluster page templates; identify true body regions; deduplicate identical text at identical geometry; reconstruct columns and art-wrapped reading order; match Docling items and outline titles to native spans; and place disagreements in `review_required`.
4. **Canonicalize.** Apply only conservative, versioned transforms and explicit human correction overlays. No parser-produced paraphrase becomes evidence.
5. **Classify.** Assign both a retrieval role and a release classification before indexing or remote disclosure.
6. **Structure and chunk.** Build the section tree, logical elements, tables, index routing graph, parent units, and tokenizer-bounded child units.
7. **Validate and stage.** Write an immutable SQLite snapshot, FTS5 rows, and a new Chroma collection; run extraction and retrieval gates.
8. **Activate for development.** Change only the SQLite `development` channel pointer after corpus-only gates pass. A failed build leaves the previous tuple active; rollback is another pointer change. The `release` channel remains unchanged until the frozen end-to-end contract passes section 18.5 and its legal/disclosure gates.

### 6.4 Hierarchy, page identity, and the index

Hierarchy is `book → chapter → section → subsection → entry`. The 489-node outline is the first coarse hierarchy signal. Visible heading text, font/geometry, the printed table of contents, and page order validate it. Raw outline titles and paths are retained, including typos; the display title comes from the verified page heading or an explicit correction overlay. Bookmark coordinates are never used as element boundaries.

Each locator stores all of:

- zero-based PDF page index;
- 1-based viewer page number;
- printed page label;
- one or more normalized page bounding boxes; and
- source character span or table-cell coordinates.

The glossary/index has two different record types:

- a definition reproduced in GM Core can be an `evidence` element after classification and review;
- a term with page references or “see/see also” behavior is `routing_only` and becomes an alias/edge to target elements.

Player Core (`PC`) page references, unresolved references, Reserved Material names, and out-of-scope targets never become GM Core evidence. Index terms improve lexical fields and query routing; they are not a flat category taxonomy and are not embedded as answer passages merely because they appear in the index.

### 6.5 Text representations and corrections

The canonical store keeps three element representations and one derived retrieval-unit field separate:

- `raw_text`: immutable parser output tied to native characters;
- `canonical_text`: conservative human-verifiable evidence text used for display and excerpts;
- `search_text`: Unicode, whitespace, line-wrap, and hyphen normalization used by FTS5; and
- `embedding_body`: canonical unit content plus only unit-local repeated context, such as a stat-block identity or table headers. It excludes the global breadcrumb and model-specific prefix.

Normalization may apply Unicode NFC, collapse presentation-only whitespace, join verified line wraps, remove soft hyphens, map the Pathfinder icon font to the explicit tokens `[reaction]`, `[free-action]`, `[one-action]`, `[two-actions]`, and `[three-actions]`, and remove exact same-text/same-box duplicates. It must preserve negation, punctuation-bearing game terms, numbers, dice expressions, currency, ranks, traits, and intentional hyphens.

A correction is an overlay with target element/cell ID, old content hash, corrected value, reason, page/bounding box, reviewer, and timestamp. It creates a new element/snapshot identity. Raw parser output is never overwritten.

### 6.6 Content and release roles

Each element has an independent retrieval role:

- `evidence`: substantive rules or GM guidance eligible for answers;
- `routing_only`: TOC/index/catalog navigation used to find evidence;
- `excluded`: covers, advertisements, running furniture, decorative art, maps, legal boilerplate, setting lore, and other declared non-evidence;
- `review_required`: potentially meaningful content that cannot yet be trusted.

It also has the release classification from section 5.3. The online retriever accepts only `evidence` from the request's leased channel tuple. A remote model additionally requires `licensed_material`; local-only review records can never cross that boundary. The configured coverage manifest is an explicit allowlist of reviewed section/element IDs, not a model-generated topic label.

Chapter 3’s setting material is default-deny for v1. Mechanical subsections elsewhere are included only after section-level review. Real sidebars remain attached to their section; the repeated outer navigation rail is furniture. Covers, credits, advertisements, and legal notices remain auditable source records but are not retrieval units.

### 6.7 Canonical document and table model

The canonical element types are:

- headings and prose paragraphs;
- complete lists and examples;
- real sidebars;
- rule/item/hazard/vehicle/rune stat blocks and their fields;
- tables, table cells, captions, headers, and footnotes;
- glossary definitions;
- routing-only index terms and target edges; and
- excluded or review-required figures/diagrams.

Docling items are mapped to native characters by page, bounding-box overlap, order, and normalized text similarity. An accepted prose element is reconstructed from those native characters, not copied from Docling’s normalized text. Unmapped, multiply mapped, or materially different items fail to review.

For tables, Docling and pdfplumber produce independent candidates. The reconciler compares regions, dimensions, headers, and cell text. Simple agreeing tables can pass automatically; disagreement, merged cells, multi-part tables, or cross-page continuation requires review. The stored table retains a cell grid with row/column spans, native cell text and geometry, caption, headers, footnotes, and a deterministic row-oriented serialization. All mechanically meaningful included tables are reviewed before development activation.

Decorative images are excluded. A mechanics-bearing diagram can enter `canonical_text` only through a human-verified transcription linked to its source region; OCR and VLM output do not participate in v1. Full-document OCR is disabled because native text covers the book's prose and tables. It is not assumed to represent every visible label: the missing chapter-divider titles on printed pages 62, 182, and 218 come from the pypdf outline plus human-verified page-region metadata, not invented parser text.

### 6.8 Chunking and parent expansion

Chunking starts from logical elements rather than pages or fixed character windows:

- a short section, list, sidebar, glossary definition, or stat block remains whole;
- adjacent paragraphs may merge only under the same lowest-level heading;
- oversized prose splits at sentence/paragraph boundaries;
- oversized stat blocks split at field boundaries while repeating the entry name, level, and traits in `embedding_body`;
- oversized tables split into row groups with the table title, column headers, and applicable footnotes repeated; and
- a unit never crosses an unrelated heading, role, table/stat-block boundary, or in-page section transition.

The initial target is 300–450 E5 tokens. Every candidate unit must fit within 480 tokens under every enabled document adapter—including prefix, breadcrumb, and tokenizer special tokens—without silent truncation. E5 is always enabled; Qwen3 joins the same-unit bake-off only if the Phase 1 hardware/time calibration admits it. The shared limit leaves headroom below each enabled adapter's pinned 512-token v1 inference limit. Overlap is allowed only inside an unavoidable split logical unit. Retrieval later expands a winning child to required siblings or its parent under the context budget instead of creating broad overlapping chunks.

The global embedding breadcrumb is a deterministic field such as `GM Core > chapter > section > subsection > content kind`. It is stored separately from `embedding_body`, rendered exactly once by the model adapter, and never appears in a citation excerpt.

### 6.9 Deterministic identity and manifests

Identity layers are separate:

- `source_document_id`: source SHA-256;
- `element_id`: source ID, page, normalized bounding box, type, reading-order ordinal, and canonical content hash;
- `retrieval_unit_id`: chunker/schema version, ordered element IDs, and canonical content hash;
- `content_snapshot_id`: hash of the complete canonical manifest and correction set;
- `retrieval_contract_id`: chunker, tokenizer, embedding, FTS, fusion, and optional reranker contract;
- `corpus_version_id`: content snapshot plus retrieval contract; and
- `application_contract_id`: corpus version plus evidence-assessment/generation models, prompts, schemas, thresholds, routing, rewrite/retry budgets, citation-repair behavior, and their versions/hashes.

The manifest records source facts; code commit and lock-file hash; Python, pypdf, pdfplumber, Docling, backend, model, SQLite, Chroma, and tokenizer versions; every parser option; model repository revisions and artifact hashes; normalization/correction/chunker/schema versions; FTS tokenizer and weights; vector dimension and distance metric; retrieval constants; record counts and digests; validation report hashes; and promotion/rollback history. Timestamps are audit fields and do not affect deterministic content IDs.

### 6.10 Extraction acceptance and update policy

Before a snapshot can be indexed or activated on the development channel:

- all 338 physical pages are accounted for and every included element has page/geometry provenance;
- all 489 bookmark destinations are resolved and all discrepancies are enumerated;
- the action-token inventory matches both kind and page/geometry location: reaction 61, free-action 34, one-action 153, two-actions 103, and three-actions 16;
- replacement/private-use glyphs and unexpected C0/C1 controls are absent or explicitly reviewed, and material numbers/negations/table cells have zero known errors;
- all 626 PDF.js-baseline text-item overlaps map to a native-layout deduplication group or an explicit discrepancy, every duplicate group produces exactly one canonical survivor before role classification, and repeated rails/headers/footers cannot leak into `evidence`;
- every mechanically meaningful table and diagram is reviewed;
- routing-only and excluded content cannot be returned as evidence;
- all mixed/unknown release classifications fail closed;
- a stratified visual review covers at least 30 pages/regions, every chapter and layout archetype, plus every anomaly;
- explicit page fixtures assert their expected outcomes:
  - page 15 preserves two-column order and a list continuation without promoting it to a heading;
  - page 53 reconstructs every compound DC-table region with correct headers, rows, and cells;
  - pages 62, 182, and 218 attach the correct human-verified visible chapter title despite its absence from native text;
  - page 95 preserves the temperature table and surrounding prose order;
  - pages 103, 108, 177, and 217 contain no unreviewed U+0008 or other unexpected control character;
  - pages 142, 144, and 174 reconcile their 92, 9, and 30 PDF.js-baseline overlaps, retain exactly one canonical survivor per duplicate group before exclusion/classification, and create no duplicate retrieval unit;
  - page 219 preserves the art-wrapped introduction's reading order;
  - page 244 preserves the stat-block fields and action symbols;
  - page 320 remains two separate 50-row, four-column tables; and
  - page 326 preserves the table-to-glossary transition and element ownership;
- a second identical run produces the same canonical IDs and content hashes; and
- corpus-only retrieval acceptance passes before the development pointer changes. Release-channel promotion additionally requires the frozen end-to-end acceptance and legal/disclosure gates in section 18.5.

The PDF is small enough that v1 performs a full rebuild for any source, parser, correction, chunking, or embedding change. It produces a manifest diff of added, removed, changed, and reclassified elements. Incremental in-place mutation is deferred. Failed staging artifacts remain quarantined for diagnosis and never affect readiness.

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
- configured channel, corpus version, retrieval contract, and application contract;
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

At request start, one short SQLite transaction reads `(channel, corpus_version_id, collection_name, retrieval_contract_id, application_contract_id)` from the configured channel and inserts a request-scoped `snapshot_lease` for that exact tuple. The lease is released in a `finally` path and has a bounded crash-expiry longer than the maximum request duration. The request then uses only that tuple; it never follows a later pointer or mixes snapshots. Local development uses `development`; an exposed/public profile is allowed to use only `release`.

The initial retrieval contract is:

1. Preserve the original question while producing a lexical-safe normalized form that retains numbers and punctuation-bearing game terms.
2. Resolve exact reviewed index aliases as ranking/query-expansion signals. Do not infer a chapter and hard-filter on it unless the user explicitly selected that scope.
3. Retrieve the top 25 `evidence` units with SQLite FTS5 BM25. Initial column weights are title `5`, reviewed aliases `4`, breadcrumb `3`, and body `1`; lower BM25 is better.
4. Embed the question with the pinned model-specific adapter and retrieve the top 25 units from the leased Chroma collection. Before fusion, resolve every returned ID through SQLite and require exactly one unit with matching corpus/content/retrieval IDs, full content hash, and `evidence` role; an unknown, duplicate, stale, or mismatched hit aborts with a typed corpus-integrity error.
5. Fuse the union with application-level Reciprocal Rank Fusion: for each unit, `rrf = Σ 1 / (60 + rank_list)` over lists in which it appears, using 1-based ranks and zero contribution for an absent list. Raw BM25 and cosine values are never added because their scales are unrelated.
6. Optionally rerank only the fused candidate pool with a pinned local cross-encoder. The reranker remains disabled unless the selection split improves retrieval while the full warm path stays below its latency target.
7. Collapse units only when both full canonical content hash and lowest-level section ID match, retaining the best fused unit. No fuzzy near-duplicate suppression is enabled initially. Select up to eight units with at most two per lowest-level section on the first pass, then backfill skipped units by fused rank if fewer than six remain.
8. Expand split lists, table row groups, stat-block fields, or adjacent same-subsection siblings under a fixed context budget.
9. Assign response-local IDs such as `S1` only after expansion and resolve their citations from SQLite.

Local Chroma does not provide the Cloud-only advanced hybrid Search API, so FTS5 and app-level fusion are intentional application responsibilities.

The initial FTS table pins `unicode61` with `remove_diacritics 2` and additional token characters `-+`; the exact creation SQL is part of the retrieval contract. The MATCH compiler accepts at most 32 normalized tokens, retains letters/numbers plus permitted game-term punctuation, double-quotes and escapes every token, joins them with `OR`, and binds the finished MATCH expression as a SQL parameter. It never concatenates the raw question or exposes FTS operators. A zero-token query skips the lexical branch rather than emitting invalid MATCH syntax.

Ranks are deterministic within the returned candidate sets: lexical candidates sort by `(bm25 ASC, retrieval_unit_id ASC)` and dense candidates by `(cosine_distance ASC, retrieval_unit_id ASC)`. Fused candidates sort by `(rrf DESC, best_input_rank ASC, retrieval_unit_id ASC)`. Exact-deduplication and the two-per-section diversity pass happen in that order. Any later fuzzy threshold, weighting, tokenizer, query compiler, cap, or tie rule is a retrieval-contract change that must be selected on selection data and rebuilt.

Embedding selection is a measured promotion gate rather than an unresolved implementation choice. E5 is the mandatory CPU baseline. If Phase 1 shows Qwen3 fits the measured memory/time budget, compare it with E5 on the same selection split and local hardware; otherwise record the deferral and evaluate E5 alone against every quality/latency/license gate. Freeze the candidate without touching acceptance data. Final promotion waits until retrieval, evidence assessment, prompts, generation model, schemas, thresholds, rewrite/retry policy, and citation-repair behavior are all frozen and the complete stack passes the sealed acceptance split once. A failure sends the design back to development and requires a newly sealed acceptance set before another final claim.

The candidates use separate, versioned adapters rather than a generic “instruction” field:

| Adapter | Query input | Document input | Pooling / normalization |
|---|---|---|---|
| E5 | Literal `query: ` followed by the trimmed original question | Literal `passage: ` followed by breadcrumb, newline, and `embedding_body` | Attention-mask mean pooling, then L2 normalization |
| Qwen3 | `Instruct: Given a Pathfinder Second Edition GM rules question, retrieve GM Core passages that answer or help adjudicate the question\nQuery:` followed by the trimmed original question | Breadcrumb, newline, and `embedding_body`; no document instruction | Last non-padding token with pinned left-padding behavior, then L2 normalization |

Every enabled adapter pins a 512-token v1 inference limit and rejects rather than silently truncates. The manifest hashes the adapter implementation, literal query/document templates, tokenizer files, special-token configuration, padding side, pooling method, output dimension, and normalization. Each vector records the hash of its fully rendered document input. If E5 and any admitted candidate fail the gates, the corpus is not ready; Qwen3 and any reranker remain optional.

Retrieval, fusion, and reranker scores are ranking signals, not probabilities or answer confidence. No score threshold can prove that a rule is absent.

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
- the configured channel's corpus coverage.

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
| `corpus` | object | Rules era, source/content/retrieval version IDs, source hash prefix, coverage summary, and preparation manifest/report hashes |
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

The model emits only IDs such as `S1`; it cannot author or alter canonical citation metadata. Code resolves each ID to:

- `corpus_version_id`, `content_snapshot_id`, and `source_document_id`;
- title/edition and source SHA-256;
- section breadcrumb and verified element title;
- zero-based PDF page index, 1-based viewer page number, and printed page label;
- one or more page bounding boxes plus native character spans, table-cell coordinates, or a reviewed transcription locator;
- exact excerpt from stored `canonical_text`;
- representation method such as native text, reviewed table, or human-verified transcription;
- canonical content hash; and
- a server-built local viewer target.

The API may omit internal geometry from its concise default view, but the canonical record remains available to local inspection. It never returns a locator, heading, excerpt, or URL authored by the model.

## 10. Citation validation

After model generation, deterministic validation:

1. parses every referenced source ID;
2. confirms the ID belongs to the request’s retrieved set;
3. confirms the retrieved evidence belongs to the request's leased channel/corpus tuple;
4. confirms each material rules claim has at least one citation;
5. constructs canonical citation objects from trusted metadata; and
6. verifies supporting excerpts against canonical stored evidence; and
7. rejects orphaned or unused generated citation references according to the final schema rules.

On failure, the workflow may make one repair attempt using the same evidence and explicit validation errors. It may not retrieve new evidence during citation repair. If repair fails, the API returns `generation_validation_failed` with no answer text.

This makes “zero fabricated citation metadata” a mechanical invariant, not a prompt aspiration.

## 11. REST API

### 11.1 Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health/live` | Process liveness only |
| `GET` | `/health/ready` | Database, Chroma, configured channel, retrieval/application contract, model configuration, and readiness |
| `GET` | `/v1/corpus` | Configured channel plus source/content/retrieval/application identities, reviewed coverage, validation status, and release mode |
| `POST` | `/v1/questions` | Submit a question or follow-up |
| `POST` | `/v1/feedback` | Submit helpful/not-helpful plus a bounded reason code |
| `GET` | `/v1/requests/{request_id}/trace` | Local/debug-only privacy-safe retrieval trace |

### 11.2 Question request

Required:

- `question`: trimmed UTF-8 string, 1–2,000 characters

Optional:

- `conversation_id`: UUID
- `include_trace`: boolean, default false; honored only in local/debug mode

English is the v1 input/output language. Spanish input over the English corpus remains a post-core extension.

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
| 503 | No valid tuple exists for the configured channel or a required dependency is unavailable |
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

### 13.1 Prepared-source and corpus records

The canonical preparation schema contains:

| Record | Responsibility |
|---|---|
| `source_documents` | Immutable source hash, byte length, edition metadata, page count, notice locator/hash, and acquisition facts |
| `preparation_runs` | Run status, code/config/tool/model versions, start/end times, report hashes, and sanitized failures |
| `source_pages` | PDF index, viewer number, printed label, dimensions, native-text hash, and page-level quality flags |
| `navigation_nodes` | Raw outline/TOC/index node, parent/order, source rectangle where present, resolved target, and discrepancy state |
| `sections` | Verified hierarchical path, page/element range, inclusion status, and source navigation links |
| `elements` | Type, order, raw/canonical/search text, page geometry, hashes, retrieval role, release class, and review state |
| `tables` / `table_cells` | Caption, dimensions, spans, headers, footnotes, native cell text/geometry, and review state |
| `index_terms` / `index_targets` | Routing alias, qualifier, target page/section/element, source work qualifier, and validation state |
| `manual_corrections` | Immutable reviewed overlays with old hash, new value, reason, locator, reviewer, and timestamp |
| `retrieval_units` / `retrieval_unit_elements` | Parent/child identity, ordered element membership, canonical text, separate breadcrumb and `embedding_body`, rendered-input token/hash fields, and locators |
| `corpus_snapshots` | Content and retrieval contracts, manifest/report hashes, collection name, counts, status, and creation time |
| `application_contracts` | Immutable corpus/retrieval tuple plus code/lock/config hashes, assessor/generation models, prompts, schemas, thresholds, routing, rewrite/retry budgets, citation repair, and deterministic contract ID |
| `corpus_channels` | One transactional pointer row each for `development` and `release`, including corpus/collection/retrieval/application contract IDs, report hashes, and activation audit fields; application contract may be null only for retrieval-only development work |
| `evaluation_runs` | Immutable run identity, partition/purpose, private golden-manifest hash, exact application/corpus/collection/retrieval tuple, code/lock hash, status, metrics, and report hash |
| `snapshot_leases` | Request- or evaluation-run-scoped pinned channel/corpus/collection/retrieval/application tuple with bounded expiry, preventing cleanup while online work or a suite can reference an old snapshot |

FTS5 is a derived index over `retrieval_units` with weighted title, reviewed alias, breadcrumb, and body columns. Foreign keys and snapshot IDs prevent a retrieval unit, correction, table cell, or navigation edge from silently crossing source revisions.

### 13.2 `audit_requests`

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

### 13.3 `retrieval_hits`

Stores:

- `request_id`
- `retrieval_unit_id`
- retriever name and pass number
- retriever-local rank and raw score/distance
- fused rank and RRF score
- optional reranker rank/score
- retrieval pass number
- whether the source was cited

### 13.4 `feedback`

Stores:

- `id`
- `request_id`
- `helpful`: boolean
- bounded reason code
- `created_at`

Free-text feedback is outside v1 to avoid introducing another content-retention surface.

### 13.5 SQLite operating settings

At connection initialization:

- foreign keys enabled;
- WAL mode enabled;
- a documented busy timeout;
- short transactions; and
- no SQLAlchemy session shared across requests or threads.

SQLite still has a single-writer constraint. PostgreSQL is required when write concurrency or multiple API replicas exceed the v1 envelope.

## 14. Chroma data model

Each validated snapshot has an immutable collection named from its `corpus_version_id`, for example `gmcore_<version-prefix>`. The preparation job supplies precomputed embeddings; Chroma's default embedding function is never implicit.

Each vector record uses `retrieval_unit_id` as its ID and stores the precomputed vector plus only minimal scalar filtering/correlation metadata. Chroma receives no document text or citation excerpt:

- `corpus_version_id`, `content_snapshot_id`, and `retrieval_contract_id`;
- `retrieval_unit_id`;
- `content_role` and lowest-level section ID; and
- the full canonical content hash.

The collection contract pins vector dimension, cosine distance, Chroma client/server versions, embedding adapter/model revision, and index configuration. Before development activation, release promotion, and startup readiness, the complete vector ID/hash set—not a sample—must equal the pinned SQLite evidence-unit set. Every online dense hit is joined back to SQLite and revalidated before fusion. Chroma does not store source text, authoritative excerpts, or citation metadata and can be rebuilt completely from SQLite.

### 14.1 Development activation, release promotion, request pinning, and cleanup

Corpus-only validation may change only the `development` row in one SQLite write transaction; its `application_contract_id` may remain null while only retrieval tooling is ready, in which case the question API is not ready. Once selection is complete, the system writes one immutable `application_contracts` row and atomically attaches that candidate ID to the matching development tuple before end-to-end testing.

A sealed acceptance run starts with one transaction that copies the exact candidate tuple, private golden-manifest hash, code/lock hash, and partition identity into an immutable `evaluation_runs` row and creates a suite-scoped lease. Every case reads the tuple from that run record, never from a mutable channel pointer. The run records completion metrics and report hash without changing its inputs. After it passes and legal/disclosure gates are cleared, final promotion verifies the passed run and copies precisely its non-null tuple/report hash to the `release` row. Neither activation nor promotion deletes or mutates former snapshots or collections. Lease transactions are serialized with activation/promotion/cleanup, so cleanup cannot race with a request or evaluation suite.

The private v1 runtime retains every snapshot referenced by either channel, the two most recently retired validated snapshots, and any older snapshot for at least 24 hours after retirement. Cleanup may remove an older SQLite snapshot's immutable rows and matching Chroma collection only when neither channel references it, the grace period has elapsed, no unexpired `snapshot_lease` references it, and a manifest-backed backup or deterministic rebuild path exists. Rollback changes one channel row to a retained validated tuple. Expired crash leases are removed only by the cleanup job after the configured maximum-request safety window.

## 15. Security design

### 15.1 Threat model

| Threat | Control |
|---|---|
| User asks the model to ignore evidence rules | System/developer prompt boundary, strict schema, citation validator, adversarial evals |
| Retrieved text contains instructions | Sources are delimited as untrusted evidence; no source can alter tools or system policy |
| A malicious PDF action or payload executes | Read-only input, non-root/resource-limited preparation container, no JavaScript/actions/plugins, no shelling out from PDF content, size/page/time limits |
| Non-authoritative content enters the corpus | Exact source-hash allowlist, element roles, section allowlist, release classification, and staged validation |
| Parser silently changes a rule | Native glyphs remain canonical; cross-parser reconciliation, hashes, correction overlays, and material-token/table review |
| Reserved or unreviewed content leaves the machine | Default-deny release classification and outbound disclosure check before every remote model request |
| Model fabricates a locator or excerpt | Model never supplies canonical citation metadata |
| Oversized input causes cost or availability pressure | Request/body/token limits and rate limiting |
| API key leaks | Environment-only secret, log redaction, secret-pattern tests, no committed `.env` |
| Chroma is reached externally | Internal Compose network; no public host port in the default profile |
| Raw conversations leak through telemetry | No raw content in normal logs/audit; external tracing disabled by default |
| Corpus update changes answers silently | Immutable snapshots, manifest diff, separate development/release channels, frozen-contract acceptance, per-request leases, and channel-pointer rollback |
| Source-derived data leaks through repository/build artifacts | Ignore PDF/corpus/vector/crop paths; use synthetic fixtures in Git/CI; scan images, logs, reports, and container layers before release |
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
- retrieved evidence IDs and ranks;
- outcome;
- token usage;
- retry counts; and
- sanitized error code.

Logs exclude raw questions, raw model responses, API keys, full source excerpts, and user-provided free text.

### 16.2 Trace endpoint

The debug-only trace endpoint reads privacy-safe audit rows and returns:

- workflow route;
- active versions;
- retrieved evidence IDs, titles, ranks, and distances;
- cited/not-cited flags;
- stage timings;
- model usage; and
- retry/repair counts.

It does not return hidden model reasoning or raw prompts.

### 16.3 Future observability

OpenTelemetry, Prometheus, managed log aggregation, and LangSmith are post-v1 options. They require a separate privacy and retention decision before raw traces can leave the local environment.

## 17. Testing strategy

### 17.1 Deterministic unit tests

- source-manifest/hash and page-label validation;
- outline recursion, destination resolution, reversal reporting, and raw-title preservation;
- coordinate conversion, repeated-furniture detection, glyph deduplication, and reading-order fixtures;
- native-to-Docling reconciliation and fail-closed ambiguity behavior;
- normalization invariants for negation, numbers, dice, punctuation, hyphens, unexpected controls, and the per-kind/location action-token inventory;
- correction-overlay preconditions and deterministic ID/hash generation;
- table-cell reconciliation/serialization and stat-block/list boundary rules;
- index alias/target parsing, Player Core quarantine, and content/release role enforcement;
- token-bound chunking under both fully rendered adapters with zero unintended truncation, plus golden E5/Qwen template/pooling tests;
- FTS tokenizer/weights, bounded safe MATCH compilation, RRF ranks/ties, exact deduplication, deterministic diversity, and parent expansion;
- citation construction and validation;
- response union invariants;
- retry and model-call budgets;
- session expiry and six-turn limit;
- input bounds and error mapping;
- log redaction; and
- cost/usage aggregation.

### 17.2 Integration tests

- SQLite migrations against a temporary database;
- preparation of small synthetic multi-column, table, sidebar, and stat-block fixtures;
- failed staging/validation leaving both channel pointers and prior collections unchanged;
- successful development activation, final release promotion, request pinning, rebuild, and per-channel rollback, including an in-flight request that finishes on its leased old tuple during concurrent pointer change and attempted cleanup;
- an acceptance suite that stays on one evaluation-run tuple while development changes, plus refusal to release a failed, mismatched, or mutated-input run;
- FTS5, Chroma, and hybrid retrieval against identical snapshot IDs, including rejection of unknown/duplicate/stale/hash-mismatched dense hits;
- lease expiry/cleanup retention without deleting an active, recent, or in-flight snapshot;
- Chroma server retrieval against approved test data;
- API question flow with fake model outputs;
- each of the three response outcomes;
- unsupported-scope behavior;
- invalid citation followed by successful repair;
- invalid citation after repair returning a safe error;
- dependency readiness failures; and
- Docker Compose health smoke test; and
- optional local-only regression run against the pinned GM Core hash, never in public CI.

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
- generated locators/excerpts that must be ignored;
- wrong source hash, extra source file, malformed outline/action, and path traversal attempts;
- evidence-role, snapshot, and release-classification bypass attempts;
- attempts to send `reserved_material`, `mixed_requires_review`, `notice_only`, or `review_required` text to a remote provider;
- source-derived content checks across Git, logs, reports, test artifacts, and container layers;
- malformed/oversized input;
- service-key enforcement in exposed mode;
- secret-like content in logs; and
- cross-session context leakage.

## 18. Evaluation design

### 18.1 Extraction and corpus evaluation

Extraction quality is evaluated separately from answer quality. The checked-in repository contains schemas plus genuinely synthetic fixtures and expected structures; a local ignored suite exercises the real PDF. The real-source report records:

- page, outline, section, element, table, cell, stat-block, index-term, and retrieval-unit counts;
- native character retention and material-token diffs;
- unresolved/mismatched navigation and cross-parser items;
- furniture leakage, duplicate glyphs, replacement/private-use characters, unexpected C0/C1 controls, and token truncation/substitution;
- table dimension/cell agreement and manual review outcomes;
- content-role and release-classification counts;
- deterministic rerun hashes; and
- all section 6.10 acceptance gates.

At least 30 stratified pages/regions and every anomaly receive visual review. All included mechanically meaningful tables and diagrams receive explicit review. Development activation and release promotion require zero known material errors in numbers, conditions, negations, action costs, table cells, or section attachment.

### 18.2 Golden question dataset

Target: 36 human-reviewed real-corpus cases, with some cases carrying more than one tag. Because their questions, labels, expected section IDs/passages, reviewer notes, and outputs are derived from the private source workflow, they remain in the ignored local evaluation directory with a versioned manifest hash. Git contains only the schema, synthetic evaluator fixtures, and release-scanned aggregate reports.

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

Create three stratified partitions: development for iterative tuning, selection for choosing every retrieval and generation component, and a sealed acceptance set used once for the final end-to-end claim. A practical 36-case starting allocation is 20/8/8. The acceptance runner pins one immutable `evaluation_runs` tuple for the whole suite. If an acceptance failure is inspected and used to change the system, those cases become development evidence and a new acceptance set must be authored and sealed.

The retrieval subset must include exact game terms/numbers, paraphrases, glossary/index aliases, table-derived answers, multi-section interactions, neighboring-rule hard negatives, and unsupported-scope cases. Each expected source label points to stable section/element IDs, not an incidental chunk ordinal.

### 18.3 Automated metrics

- retrieval hit@1 and hit@5;
- mean reciprocal rank;
- expected-source recall;
- multi-evidence recall;
- metrics by exact-term, paraphrase, alias, table, multi-rule, and hard-negative class;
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

Report BM25-only, dense-only, RRF, and RRF-plus-reranker ablations on development and selection data. Tune only on development data and choose the smallest selection-set retrieval configuration that passes quality, latency, memory, and license gates. Use development/selection only to choose prompts and the evidence-assessment/generation models. Then freeze the full end-to-end contract—including retrieval snapshot/adapter/reranker, both model revisions, prompts, schemas, thresholds, routing, rewrite/retry budgets, and citation repair—before one untouched acceptance run. Acceptance outcomes cannot choose any component or parameter.

### 18.4 Human review

The reviewer scores:

- faithfulness to cited text;
- whether the answer overstates evidence;
- usefulness at a live table;
- neutrality of Ruling Request options;
- separation of official rules and generated advice; and
- clarity/conciseness.

Human labels calibrate any optional model grader. LLM-as-judge is not an acceptance authority in v1.

### 18.5 Acceptance gates

- 100% emitted citation IDs valid for the request
- Retrieval hit@5 at least 90%
- Extraction gates in section 6.10 pass with zero unresolved material errors
- Semantic outcome accuracy at least 90%
- Zero fabricated citations
- Zero labeled edge cases asserted as official rules
- Unsupported-scope questions do not become false rules gaps
- All deterministic unit and integration tests pass
- Human review completed and recorded
- Latency, usage, and cost reported honestly
- One passed immutable acceptance-run record binds the sealed golden-manifest hash, exact application/corpus tuple, code/lock hash, metrics, and report hash

## 19. Performance validation

The benchmark report separates local system performance from external-provider performance.

### 19.1 Local retrieval benchmark

- warm model and database;
- at least 200 retrieval operations sampled from or derived from the golden questions;
- up to 10 concurrent clients;
- report query normalization, embedding, FTS5, Chroma, fusion, optional reranking, expansion, and total p50/p95/p99 plus errors, memory, and machine specifications;
- target warm retrieval p95 below 300 ms.

### 19.2 API/load benchmark with fake model

- exercise validation, session store, retrieval, audit writes, and response serialization;
- 10 concurrent clients;
- bounded run duration and request count;
- isolates application concurrency from provider variance.

### 19.3 Live end-to-end benchmark

- one controlled run of the sealed acceptance partition with the frozen end-to-end contract; development/selection runs are reported separately;
- record provider and total latency, tokens, retries, and cost;
- target p95 below 8 seconds under the documented live workload;
- do not claim 10-user live-provider scale unless it is actually tested within account rate limits and budget.

Embedding/reranker cold-start and full offline preparation time must be reported separately and excluded from warm online latency. Model caches are populated by an explicit version-pinned bootstrap step and used offline during preparation and query serving.

## 20. Docker and process topology

Default Compose topology:

| Service | Lifecycle | Purpose |
|---|---|---|
| `migrate` | One-shot | Apply reviewed Alembic migrations |
| `model-bootstrap` | Opt-in one-shot | Download and verify pinned Docling/embedding/reranker artifacts before offline use |
| `prepare` | Opt-in one-shot profile | Read the PDF from a read-only bind mount, build/validate staging artifacts, and optionally activate only the private development channel |
| `chroma` | Long-running, internal | Server-backed persistent vector database |
| `api` | Long-running, only exposed service | FastAPI application |

Named volumes persist:

- SQLite application data;
- Chroma data; and
- a versioned model cache shared read-only with `prepare`/`api` after bootstrap; and
- ignored private preparation artifacts and QA reports.

The heavy Docling preparation dependencies use a dedicated image target/profile so the online API image does not need PDF layout models. The source PDF is a read-only bind mount and no source-derived data is baked into an image. After model bootstrap, preparation runs with Hugging Face offline mode, remote Docling services disabled, external plugins disabled, and only the internal Chroma/SQLite paths reachable.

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
- no valid tuple exists for the configured channel;
- Chroma is unreachable;
- the SQLite and Chroma snapshot/count/contract checks disagree;
- the configured run mode would remotely disclose content that is not reviewed `licensed_material`;
- the channel's required corpus/application validation report is missing or failed;
- an exposed/public profile is configured for any channel other than `release`; or
- required model configuration is absent.

## 22. Proposed package boundaries

This is a design map, not an implementation already created.

```text
src/rules_arbiter/
  api/              # HTTP routes, dependencies, Problem Details
  preparation/      # PDF preflight, extraction, reconciliation, QA, staging, and development activation
  corpus/           # Canonical source/section/element/table/unit models and policies
  domain/           # Response types, evidence decisions, invariants
  workflow/         # LangGraph state, nodes, conditional edges
  retrieval/        # FTS5/Chroma adapters, RRF, reranking, and parent expansion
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
| Source hash or preflight mismatch | Preparation command fails before extraction | Channel pointers unchanged; discrepancy report retained |
| Parser disagreement or unreviewed material element | Preparation validation fails | Element quarantined; channel pointers unchanged |
| Release/disclosure classification fails | Remote model path disabled; typed readiness/configuration error | No content leaves the machine |
| Staging SQLite/Chroma validation fails | Preparation command fails | Staging retained/quarantined; channel pointers unchanged |
| Active SQLite/Chroma snapshot mismatch | Readiness false; 503 | No retrieval or model call |
| No valid configured-channel tuple | 503 `corpus_unavailable` | No model call |
| Chroma unavailable | 503 `retrieval_unavailable` | Audit sanitized failure |
| SQLite unavailable | Readiness false; 503 | No untracked answer |
| OpenAI timeout | 504 after request-wide retry budget | No speculative fallback |
| Provider refusal | Typed 502/appropriate safe provider error | Refusal metadata audited |
| Structured output invalid | One repair, then 502 | Invalid text withheld |
| Citation ID invalid | One repair, then 502 | Invalid text withheld |
| Question clearly outside v1 | 422 `unsupported_scope` | No Ruling Request |
| Retrieval still weak after rewrite | Ruling Request using narrow “no explicit resolution found” wording when in scope | Retrieval passes audited |
| Source conflict | Ruling Request with conflict reason | Both sources retained/cited |
| Session expired | Treat request as a new conversation and indicate new session ID | No durable chat recovery |

## 24. Production migration path

| v1 | Production direction | Trigger |
|---|---|---|
| SQLite | PostgreSQL | Multiple writers, replicas, or operational durability requirements |
| In-memory sessions | Redis with TTL | More than one API instance |
| Local Chroma server | Secured managed Chroma, separately operated Chroma, or evaluated pgvector consolidation | Public deployment, backup, auth, or operational scale |
| Local JSON logs | Central logs plus OpenTelemetry metrics/traces | Multi-service diagnosis and SLOs |
| Service API key | Identity-aware gateway and authorization | Multi-user/public product |
| Docker Compose | Kubernetes or managed container platform | Replicas, rolling deploys, autoscaling |

These are migration stories, not v1 implementation commitments. The immutable manifest, canonical IDs, derived-index boundary, and promotion contract remain valid across those migrations.

## 25. Configuration surface

Configuration groups:

- application environment and bind mode;
- service authentication/rate limits;
- SQLite URL and timeouts;
- Chroma host, collection, and network settings;
- source manifest and read-only PDF path for the one-shot preparation profile;
- private artifact, QA-report, and model-cache paths;
- configured channel, corpus/application identities, and release/disclosure mode;
- pinned embedding and optional reranker contract;
- evidence and answer model IDs;
- reasoning effort;
- provider timeout, output-token cap, and retry budget;
- session turn limit and TTL;
- input/body limits;
- raw-content retention flag, default false;
- logging level/redaction mode; and
- opt-in live-test/evaluation budgets.

Secrets are never given defaults in committed files. A checked-in `.env.example` contains names and safe placeholders only.

Parser options, normalization rules, section allowlists, correction overlays, chunking rules, FTS weights, RRF constants, and model revisions are versioned configuration artifacts, not casual environment overrides. Changing one creates a new retrieval/content contract and requires validation.

## 26. Engineering and CI quality gates

Before a change is accepted:

- formatting passes;
- linting passes;
- static typing passes at the agreed strictness;
- deterministic tests pass;
- database migration checks pass;
- synthetic preparation/reconciliation tests pass;
- manifests and generated schema examples validate;
- no secret patterns are present;
- no source PDF or unapproved source-derived artifact is tracked or included in an image;
- relevant golden retrieval/evaluation checks pass;
- Docker image builds;
- Compose health smoke test passes; and
- documentation and decision log are updated when behavior or architecture changes.

## 27. Current official references

### Pathfinder source and licensing

- [Pathfinder Second Edition GM Core — official local PDF](../Pathfinder%202e%20GM%20Core.pdf)
- [Official GM Core product page](https://paizo.com/products/btq02eok?Pathfinder-GM-Core=)
- [Paizo licenses](https://paizo.com/licenses)
- [ORC License and AxE](https://paizo.com/orclicense)
- [Paizo Community Use Policy](https://paizo.com/licenses/communityuse)
- [Paizo Terms of Use](https://paizo.com/paizo/termsofuse)

### OpenAI

- [Current GPT-5.6 model guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.6)
- [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
- [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)

### LangChain and LangGraph

- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
- [ChatOpenAI integration and Structured Outputs](https://docs.langchain.com/oss/python/integrations/chat/openai)
- [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)

### PDF preparation

- [Docling document model](https://docling-project.github.io/docling/concepts/docling_document/)
- [Docling PDF pipeline and heading-hierarchy options](https://docling-project.github.io/docling/reference/pipeline_options/)
- [Docling advanced/offline options](https://docling-project.github.io/docling/usage/advanced_options/)
- [pypdf outline handling](https://pypdf.readthedocs.io/en/stable/user/handling-outlines.html)
- [pypdf `PdfReader`](https://pypdf.readthedocs.io/en/stable/modules/PdfReader.html)
- [pdfplumber text, geometry, tables, and visual debugging](https://github.com/jsvine/pdfplumber)

### Retrieval and storage

- [`multilingual-e5-small` model card](https://huggingface.co/intfloat/multilingual-e5-small)
- [`Qwen3-Embedding-0.6B` model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
- [Sentence Transformers retrieve-and-rerank guidance](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)
- [Chroma Python clients](https://docs.trychroma.com/reference/python)
- [Chroma client/server mode](https://docs.trychroma.com/docs/run-chroma/client-server)
- [Chroma collection configuration](https://docs.trychroma.com/docs/collections/configure)
- [Chroma adding embeddings without documents](https://docs.trychroma.com/docs/collections/add-data)
- [Chroma Search API availability](https://docs.trychroma.com/cloud/search-api/overview)
- [SQLite FTS5 and BM25](https://www.sqlite.org/fts5.html)
- [Cormack, Clarke, and Buettcher — Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf)
- [SQLAlchemy session lifecycle](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)
- [Alembic autogeneration limitations](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
- [SQLite WAL](https://www.sqlite.org/wal.html)

### API, testing, and containers

- [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [FastAPI dependency overrides](https://fastapi.tiangolo.com/advanced/testing-dependencies/)
- [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/)
- [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/)
