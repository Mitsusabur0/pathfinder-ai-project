"""Fail-closed PDF identity, structure, and safety preflight.

This command verifies the exact source bytes before any parser or model sees them, inventories page
labels/outline/actions, and records the complete source legal-notice page in an ignored private
manifest. Console output has hashes/counts only; source-derived text never enters ordinary logs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

from pypdf import PdfReader

EXPECTED_SHA256 = "8d1d540e6e649277342cbb1b09d22f8609302a94d4dea6a2bda65179d4c3276e"
EXPECTED_BYTES = 16_518_018
EXPECTED_PAGES = 338
EXPECTED_OUTLINE_NODES = 489
NOTICE_TERMS = ("ORC Notice", "Reserved Material", "Expressly Designated Licensed Material")


def sha256_bytes(path: Path) -> str:
    """Hash a file incrementally so peak memory does not scale with source size."""

    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def outline_count(items: list[Any]) -> int:
    """Count outline destinations while ignoring the nested-list containers themselves."""

    return sum(outline_count(item) if isinstance(item, list) else 1 for item in items)


def inspect_actions(reader: PdfReader) -> dict[str, int | bool]:
    """Inventory active-content surfaces without executing or following any action."""

    root = cast(Any, reader.trailer["/Root"])
    names = cast(Any, root.get("/Names") or {})
    annotations = 0
    action_annotations = 0
    for page in reader.pages:
        page_annotations = cast(list[Any], page.get("/Annots") or [])
        annotations += len(page_annotations)
        for reference in page_annotations:
            annotation = reference.get_object()
            if "/A" in annotation or "/AA" in annotation:
                action_annotations += 1
    return {
        "catalog_open_action": "/OpenAction" in root,
        "catalog_additional_actions": "/AA" in root,
        "javascript_name_tree": "/JavaScript" in names,
        "embedded_files_name_tree": "/EmbeddedFiles" in names,
        "annotation_count": annotations,
        "action_annotation_count": action_annotations,
    }


def find_notice_page(reader: PdfReader) -> tuple[int, str, str]:
    """Locate the page containing all required source notice headings."""

    matches: list[tuple[int, str, str]] = []
    for index, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if all(term.casefold() in text.casefold() for term in NOTICE_TERMS):
            matches.append((index + 1, reader.page_labels[index], text))
    if len(matches) != 1:
        raise ValueError(f"expected one complete legal-notice page, found {len(matches)}")
    return matches[0]


def build_manifest(source_path: Path) -> dict[str, Any]:
    """Verify invariants and construct the private source/provenance record."""

    actual_hash = sha256_bytes(source_path)
    actual_bytes = source_path.stat().st_size
    if actual_hash != EXPECTED_SHA256 or actual_bytes != EXPECTED_BYTES:
        raise ValueError("source bytes do not match the reviewed GM Core revision")

    reader = PdfReader(source_path, strict=True)
    if reader.is_encrypted:
        raise ValueError("encrypted PDF input is not accepted")
    count = outline_count(reader.outline)
    if len(reader.pages) != EXPECTED_PAGES or count != EXPECTED_OUTLINE_NODES:
        raise ValueError("source page/outline structure differs from the reviewed revision")

    notice_viewer_page, notice_printed_page, notice_text = find_notice_page(reader)
    return {
        "manifest_schema_version": "source-manifest-v1",
        "recorded_at": datetime.now(UTC).isoformat(),
        "source": {
            "filename": source_path.name,
            "byte_length": actual_bytes,
            "sha256": actual_hash,
            "viewer_page_count": len(reader.pages),
            "outline_node_count": count,
            "metadata": {str(key): str(value) for key, value in (reader.metadata or {}).items()},
        },
        "safety_inventory": inspect_actions(reader),
        "legal_notice": {
            "viewer_page": notice_viewer_page,
            "printed_page": notice_printed_page,
            "representation_method": "pypdf_native_text_pending_human_geometry_review",
            "text": notice_text,
            "content_hash": hashlib.sha256(notice_text.encode("utf-8")).hexdigest(),
            "release_class": "notice_only",
            "human_review_complete": False,
        },
        "review": {
            "source_identity_reviewed": True,
            "legal_text_and_geometry_reviewed": False,
            "qualified_ai_and_publication_review_complete": False,
        },
    }


def parse_args(arguments: list[str]) -> argparse.Namespace:
    """Parse explicit source/output paths for local and container use."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("private/manifests/gm-core-source.json"),
    )
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    """Run preflight and write the ignored manifest only after every invariant passes."""

    options = parse_args(arguments if arguments is not None else sys.argv[1:])
    manifest = build_manifest(options.source.resolve())
    options.output.parent.mkdir(parents=True, exist_ok=True)
    options.output.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        "Verified source: "
        f"sha256={manifest['source']['sha256']} "
        f"pages={manifest['source']['viewer_page_count']} "
        f"outline_nodes={manifest['source']['outline_node_count']} "
        f"private_manifest={options.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
