# Phase 1 calibration status

> Status: Automated measurements complete; human review and rebaseline pending  
> Measured: 2026-07-28  
> Private machine-readable reports: ignored under `private/calibration/`

This document contains only non-reconstructive aggregate measurements. It does not contain extracted
rules text, page crops, model vectors, or per-page source output.

## Scope

The sample contains 20 stratified viewer pages: the approved regression pages for column/list order,
compound DC tables, visible chapter titles, table/prose order, control-character hygiene, duplicate
handling, art-wrapped order, stat blocks/actions, the two 50×4 tables, table-to-glossary ownership,
plus representative introductory, environmental, and legal-notice material.

The exact PDF passed preflight at 16,518,018 bytes, 338 viewer pages, 489 outline nodes, and SHA-256
`8d1d540e6e649277342cbb1b09d22f8609302a94d4dea6a2bda65179d4c3276e`. The complete legal notice
was found on viewer page 336 / printed page 335 and stored only in the ignored private manifest.

## Automated measurements

Machine: Windows 11, AMD64 6 physical/12 logical cores, 15.93 GiB RAM, Python 3.12.13.

| Stage | Measurement |
|---|---|
| pypdf + pdfplumber | 4.08 s summed parser time; 255.3 MiB peak RSS |
| Native inventory | 29 table candidates; 188 cells; 0 control characters in normalized sampled text |
| Cross-extractor order similarity | Mean 0.569; this is a review warning, not an acceptance score |
| Docling | 59.00 s warm; 1,033 proposed items; 2.45 GiB peak RSS |
| E5 documents | 94 units; 10.24 units/s; max 380 rendered tokens |
| E5 queries | 17.14 ms median; 17.75 ms p95 warm latency |
| E5 contract | Revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`; 384 dimensions; L2 normalized |
| Qwen3 documents | 32 units; 0.140 units/s; max 471 rendered tokens |
| Qwen3 queries | 794.47 ms median; 838.83 ms p95 warm latency |
| Qwen3 contract | Revision `97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3`; 1024 dimensions; L2 normalized |

The initial cache-warming Docling stage took 79.21 seconds; the table reports the subsequent run that
used the pinned local artifacts. E5 load time is recorded separately from document/query inference.
The model cache remains local and ignored.

Private report identities:

- source manifest SHA-256: `8f9fbdce9a89dd1927a6f370d64d38d5264b036d44dfe694e5450b0bc94b903f`;
- pinned parser/E5 report SHA-256: `3f49d277ab0362de66f1a7ceebb1454d85347a89a81df723636322c3d93e1742`;
  and
- Qwen3 feasibility report SHA-256: `55caaf603d52d0fb8cfa8fa95031491f40c34852d12e47926b746452aa960d79`.

## Decision and remaining gate

E5 remains the CPU baseline. Qwen3 fits memory but is deferred under D-034 because it is roughly 73×
slower for sampled document throughput and 46× slower for sampled warm queries. This is a hardware
and latency decision, not a claim about retrieval quality.

The following D-033 measurements still require real human review and cannot be inferred from parser
output:

- review minutes by layout class;
- table cells reviewed per hour;
- correction rate after native/Docling reconciliation;
- true automatic reconciliation rate under the approved material-error criteria;
- full-source layout/workload inventory; and
- the forecast formula, 25% contingency, revised Phase 2 range, and explicit user approval.

Bulk Phase 2 preparation remains blocked until those measurements and the rebaseline or narrower
evidence allowlist are explicitly approved. Foundation implementation may continue meanwhile.
