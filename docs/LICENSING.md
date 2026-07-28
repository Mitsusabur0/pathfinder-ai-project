# Licensing and provenance gates

> Status: Phase 1 foundation; legal review still required before remote model use or publication  
> Last reviewed against official online materials: 2026-07-28

This file separates the project's software license from source-data permissions. It is an
engineering control and review checklist, not legal advice.

## Software

Project code is licensed under the repository's MIT `LICENSE`. That license expressly does not
cover the GM Core PDF, extracted text, page images, embeddings, vectors, private evaluation data,
or any other source-derived artifact.

## Current source-policy findings

- Paizo describes GM Core as published under the Open RPG Creative (ORC) License.
- ORC use is limited to Licensed Material and requires the correct ORC notice and upstream
  attribution. Reserved Material includes trademarks, setting/lore expression, characters,
  visual art, and maps unless expressly designated otherwise.
- Paizo's Community Use Policy is for free, unofficial projects and has its own mandatory notice,
  credit, contact, and other requirements. It must not be assumed to cover a commercial service.
- These public policies do not by themselves resolve every issue created by embeddings, hosted
  retrieval, model-provider disclosure, or redistribution of a full extracted corpus. Qualified
  review or written clarification remains a hard gate for those actions.

Official review sources:

- <https://paizo.com/licenses>
- <https://paizo.com/orclicense>
- <https://paizo.com/licenses/communityuse>
- <https://paizo.com/products/btq02eok?Pathfinder-GM-Core=>

## Required private source record

The ignored private manifest must contain:

- source filename, byte length, and SHA-256;
- product/edition identity and acquisition provenance;
- viewer-page and printed-page mapping;
- the complete notice, attribution, Reserved Material, and Expressly Designated Licensed Material
  text requested by printed page 335, plus an exact locator and content hash;
- reviewer identity/date and classification decision; and
- parser/model/configuration versions and hashes.

The initial pinned source facts are filename `Pathfinder 2e GM Core.pdf`, 16,518,018 bytes, and
SHA-256 `8d1d540e6e649277342cbb1b09d22f8609302a94d4dea6a2bda65179d4c3276e`.
The page-335 notice itself remains in the ignored private manifest rather than this public file.

## Default-deny disclosure checklist

Every item must be explicitly reviewed before a source-derived artifact can cross the named
boundary. Unknown or mixed classification fails closed.

- [ ] Git index and repository history contain no PDF or source-derived content.
- [ ] CI artifacts and caches contain only code and genuinely synthetic fixtures.
- [ ] Container layers contain no source, extraction, corpus, crop, report, or model secret.
- [ ] Logs and screenshots contain no raw question, answer, source excerpt, or secret.
- [ ] Public reports contain only reviewed, non-reconstructive aggregate data.
- [ ] Chroma contains IDs/vectors/minimal scalar metadata, never canonical source text.
- [ ] API excerpts are drawn only from the request's reviewed licensed evidence.
- [ ] Remote model calls are disabled until reviewed content classification and the AI-use gate pass.
- [ ] Any ORC release includes a complete, reviewed ORC notice and upstream attribution.
- [ ] Any reliance on Community Use includes its current notice and keeps the project free and
      explicitly unofficial.

## Notice placeholders

`ORC_RELEASE_NOTICE_PENDING_REVIEW` and `COMMUNITY_USE_NOTICE_PENDING_REVIEW` are deliberate
placeholders. They must never be presented as completed compliance. The final text must be copied
from the then-current official policy and the source's reviewed attribution record.

Rules Arbiter is unofficial and is not published, endorsed, or specifically approved by Paizo.

