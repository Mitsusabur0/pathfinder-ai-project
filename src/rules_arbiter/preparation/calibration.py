"""Representative Phase 1 extraction and CPU-embedding calibration.

The command samples the approved 20-page regression slice, measures pypdf/pdfplumber reconciliation,
optionally runs Docling without OCR/remote services/plugins, and benchmarks the pinned E5 adapter.
It writes aggregate metrics to ignored private storage and never writes extracted source text to its
report. Human review rates remain explicitly pending rather than being guessed by automation.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import statistics
import sys
import threading
import time
import tomllib
import unicodedata
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import pdfplumber
import psutil
from pypdf import PdfReader, PdfWriter

from rules_arbiter.preparation.preflight import EXPECTED_SHA256, sha256_bytes

# Viewer pages are named explicitly because printed labels are offset by the front cover.
CALIBRATION_VIEWER_PAGES = (
    15,
    53,
    62,
    95,
    103,
    108,
    142,
    144,
    174,
    177,
    182,
    217,
    218,
    219,
    244,
    320,
    326,
    6,
    90,
    336,
)


class PeakMemorySampler:
    """Poll process RSS during native-heavy parser/model operations."""

    def __init__(self) -> None:
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.peak_bytes = psutil.Process().memory_info().rss

    def __enter__(self) -> PeakMemorySampler:
        def sample() -> None:
            process = psutil.Process()
            while not self._stop.wait(0.05):
                self.peak_bytes = max(self.peak_bytes, process.memory_info().rss)

        self._thread = threading.Thread(target=sample, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
        self.peak_bytes = max(self.peak_bytes, psutil.Process().memory_info().rss)


def normalized_text(value: str) -> str:
    """Normalize representation noise only; do not rewrite semantic punctuation or numbers."""

    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", value)).strip()


def package_versions() -> dict[str, str]:
    """Record the exact installed parser/model packages behind measurements."""

    names = ("pypdf", "pdfplumber", "docling", "sentence-transformers", "torch", "transformers")
    return {name: importlib.metadata.version(name) for name in names}


def native_measurements(source: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Measure both native extraction paths and retain page text in memory for later comparisons."""

    pypdf_reader = PdfReader(source, strict=True)
    measurements: list[dict[str, Any]] = []
    page_texts: list[str] = []
    with pdfplumber.open(source) as plumber_pdf:
        for viewer_page in CALIBRATION_VIEWER_PAGES:
            index = viewer_page - 1
            started = time.perf_counter()
            pypdf_text = pypdf_reader.pages[index].extract_text() or ""
            pypdf_seconds = time.perf_counter() - started

            started = time.perf_counter()
            plumber_page = plumber_pdf.pages[index]
            plumber_text = plumber_page.extract_text(layout=True) or ""
            words = plumber_page.extract_words()
            tables = plumber_page.find_tables()
            plumber_seconds = time.perf_counter() - started

            left = normalized_text(pypdf_text)
            right = normalized_text(plumber_text)
            ratio = (
                SequenceMatcher(None, left, right, autojunk=False).ratio() if left or right else 1.0
            )
            control_characters = sum(
                1 for character in right if unicodedata.category(character) == "Cc"
            )
            measurements.append(
                {
                    "viewer_page": viewer_page,
                    "printed_page": pypdf_reader.page_labels[index],
                    "layout_class": "pending_human_label",
                    "pypdf_seconds": pypdf_seconds,
                    "pdfplumber_seconds": plumber_seconds,
                    "pypdf_character_count": len(pypdf_text),
                    "native_character_count": len(plumber_page.chars),
                    "word_count": len(words),
                    "detected_table_count": len(tables),
                    "detected_table_cell_count": sum(len(table.cells) for table in tables),
                    "native_text_similarity": ratio,
                    "control_character_count": control_characters,
                }
            )
            page_texts.append(plumber_text)
    return measurements, page_texts


def write_slice(source: Path, destination: Path) -> None:
    """Create the ignored 20-page Docling input without modifying the source."""

    reader = PdfReader(source, strict=True)
    writer = PdfWriter()
    for viewer_page in CALIBRATION_VIEWER_PAGES:
        writer.add_page(reader.pages[viewer_page - 1])
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as output:
        writer.write(output)


def run_docling(source_slice: Path, model_config_path: Path) -> dict[str, Any]:
    """Run layout/table proposals with every disallowed enrichment path disabled."""

    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import LayoutOptions, PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    model_config = tomllib.loads(model_config_path.read_text(encoding="utf-8"))["docling"]
    artifacts_value = os.environ.get("RULES_ARBITER_DOCLING_ARTIFACTS_PATH")
    options = PdfPipelineOptions(
        enable_remote_services=False,
        allow_external_plugins=False,
        do_ocr=False,
        do_picture_classification=False,
        do_picture_description=False,
        do_chart_extraction=False,
        do_table_structure=True,
        do_code_enrichment=False,
        do_formula_enrichment=False,
        generate_page_images=False,
        generate_picture_images=False,
        generate_table_images=False,
        artifacts_path=Path(artifacts_value) if artifacts_value else None,
    )
    if not isinstance(options.layout_options, LayoutOptions):
        raise TypeError("the pinned Docling contract requires LayoutOptions")
    options.layout_options.model_spec.revision = model_config["layout_revision"]
    converter = DocumentConverter(
        allowed_formats=[InputFormat.PDF],
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)},
    )
    started = time.perf_counter()
    result = converter.convert(source_slice)
    seconds = time.perf_counter() - started
    markdown = result.document.export_to_markdown()
    item_count = sum(1 for _item, _level in result.document.iterate_items())
    return {
        "status": "completed",
        "seconds": seconds,
        "proposed_item_count": item_count,
        "exported_character_count": len(markdown),
        "configuration": {
            "ocr": False,
            "remote_services": False,
            "external_plugins": False,
            "picture_or_chart_enrichment": False,
            "table_structure": True,
            "layout_revision": model_config["layout_revision"],
            "table_revision": model_config["table_revision"],
        },
    }


def bounded_passages(page_texts: list[str], max_words: int = 180) -> list[str]:
    """Create representative calibration units without persisting their licensed text."""

    passages: list[str] = []
    for text in page_texts:
        words = normalized_text(text).split()
        passages.extend(
            " ".join(words[index : index + max_words]) for index in range(0, len(words), max_words)
        )
    return [passage for passage in passages if passage]


def benchmark_e5(page_texts: list[str], model_config_path: Path) -> dict[str, Any]:
    """Measure the pinned E5 document adapter and warmed synthetic query adapter on CPU."""

    from sentence_transformers import SentenceTransformer

    config = tomllib.loads(model_config_path.read_text(encoding="utf-8"))["e5"]
    started = time.perf_counter()
    model = SentenceTransformer(
        config["model_id"],
        revision=config["revision"],
        device="cpu",
        trust_remote_code=False,
    )
    load_seconds = time.perf_counter() - started
    passages = bounded_passages(page_texts)
    rendered = [f"{config['document_prefix']}{passage}" for passage in passages]
    token_lengths = [
        len(tokens) for tokens in model.tokenizer(rendered, add_special_tokens=True)["input_ids"]
    ]
    if max(token_lengths, default=0) > 480:
        raise ValueError("calibration passage exceeds the approved 480-token rendered limit")

    started = time.perf_counter()
    vectors = model.encode(
        rendered, batch_size=16, normalize_embeddings=True, show_progress_bar=False
    )
    document_seconds = time.perf_counter() - started
    query = f"{config['query_prefix']}synthetic rules calibration query"
    model.encode([query], normalize_embeddings=True, show_progress_bar=False)
    query_samples: list[float] = []
    for _ in range(25):
        started = time.perf_counter()
        model.encode([query], normalize_embeddings=True, show_progress_bar=False)
        query_samples.append((time.perf_counter() - started) * 1_000)
    return {
        "status": "completed",
        "model_id": config["model_id"],
        "revision": config["revision"],
        "license": config["license"],
        "load_seconds": load_seconds,
        "document_count": len(rendered),
        "document_seconds": document_seconds,
        "documents_per_second": len(rendered) / document_seconds,
        "warm_query_latency_ms": {
            "median": statistics.median(query_samples),
            "p95": sorted(query_samples)[int(len(query_samples) * 0.95) - 1],
        },
        "dimension": int(vectors.shape[1]),
        "max_rendered_tokens": max(token_lengths, default=0),
        "normalization": config["normalization"],
    }


def benchmark_qwen3(page_texts: list[str], model_config_path: Path) -> dict[str, Any]:
    """Measure the approved left-padded, last-token-pooled Qwen3 adapter on CPU."""

    import torch
    import torch.nn.functional as functional
    from transformers import AutoModel, AutoTokenizer

    config = tomllib.loads(model_config_path.read_text(encoding="utf-8"))["qwen3"]
    started = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        padding_side=config["padding_side"],
        trust_remote_code=False,
    )
    model = AutoModel.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        trust_remote_code=False,
    ).to("cpu")
    model.eval()
    load_seconds = time.perf_counter() - started

    # Thirty-two units are enough to determine whether this optional 0.6B candidate fits the host.
    documents = bounded_passages(page_texts)[:32]

    def encode(texts: list[str]) -> Any:
        batch = tokenizer(texts, padding=True, truncation=False, return_tensors="pt")
        token_count = int(batch["attention_mask"].sum(dim=1).max().item())
        if token_count > int(config["max_input_tokens"]):
            raise ValueError("Qwen3 calibration input exceeds its pinned token limit")
        with torch.no_grad():
            output = model(**batch)
            embeddings = output.last_hidden_state[:, -1]
            return functional.normalize(embeddings, p=2, dim=1), token_count

    started = time.perf_counter()
    max_tokens = 0
    document_vectors = []
    for index in range(0, len(documents), 4):
        vectors, batch_max_tokens = encode(documents[index : index + 4])
        document_vectors.append(vectors)
        max_tokens = max(max_tokens, batch_max_tokens)
    document_seconds = time.perf_counter() - started

    query = f"Instruct: {config['query_instruction']}\nQuery:synthetic rules calibration query"
    encode([query])
    query_samples: list[float] = []
    for _ in range(10):
        started = time.perf_counter()
        encode([query])
        query_samples.append((time.perf_counter() - started) * 1_000)

    dimension = int(document_vectors[0].shape[1])
    return {
        "status": "completed",
        "model_id": config["model_id"],
        "revision": config["revision"],
        "license": config["license"],
        "load_seconds": load_seconds,
        "document_count": len(documents),
        "document_seconds": document_seconds,
        "documents_per_second": len(documents) / document_seconds,
        "warm_query_latency_ms": {
            "median": statistics.median(query_samples),
            "p95": sorted(query_samples)[int(len(query_samples) * 0.95) - 1],
        },
        "dimension": dimension,
        "max_rendered_tokens": max_tokens,
        "normalization": config["normalization"],
        "padding_side": config["padding_side"],
        "pooling": config["pooling"],
        "query_instruction_hash": hashlib.sha256(
            config["query_instruction"].encode("utf-8")
        ).hexdigest(),
        "document_instruction": config["document_instruction"],
    }


@contextmanager
def measured_stage() -> Iterator[PeakMemorySampler]:
    """Expose peak RSS consistently for each calibration stage."""

    with PeakMemorySampler() as sampler:
        yield sampler


def parse_args(arguments: list[str]) -> argparse.Namespace:
    """Parse explicit paths and opt-outs; all outputs default to ignored storage."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--skip-docling", action="store_true")
    parser.add_argument("--skip-embeddings", action="store_true")
    parser.add_argument("--benchmark-qwen", action="store_true")
    parser.add_argument("--model-config", type=Path, default=Path("config/models.toml"))
    parser.add_argument("--output", type=Path, default=Path("private/calibration/phase1.json"))
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    """Run automated measurements and write a private, review-incomplete report."""

    options = parse_args(arguments if arguments is not None else sys.argv[1:])
    source = options.source.resolve()
    if sha256_bytes(source) != EXPECTED_SHA256:
        raise SystemExit("calibration source does not match the reviewed source hash")

    started = time.perf_counter()
    with measured_stage() as native_memory:
        page_metrics, page_texts = native_measurements(source)
    native = {
        "seconds": sum(page["pypdf_seconds"] + page["pdfplumber_seconds"] for page in page_metrics),
        "peak_rss_bytes": native_memory.peak_bytes,
        "mean_native_text_similarity": statistics.mean(
            page["native_text_similarity"] for page in page_metrics
        ),
        "pages": page_metrics,
    }

    slice_path = options.output.parent / "gm-core-calibration-slice.pdf"
    docling: dict[str, Any] = {"status": "skipped_by_option"}
    if not options.skip_docling:
        write_slice(source, slice_path)
        with measured_stage() as docling_memory:
            docling = run_docling(slice_path, options.model_config)
        docling["peak_rss_bytes"] = docling_memory.peak_bytes

    embeddings: dict[str, Any] = {"status": "skipped_by_option"}
    if not options.skip_embeddings:
        with measured_stage() as embedding_memory:
            embeddings = benchmark_e5(page_texts, options.model_config)
        embeddings["peak_rss_bytes"] = embedding_memory.peak_bytes

    qwen3: dict[str, Any] = {"status": "not_run"}
    if options.benchmark_qwen:
        with measured_stage() as qwen_memory:
            qwen3 = benchmark_qwen3(page_texts, options.model_config)
        qwen3["peak_rss_bytes"] = qwen_memory.peak_bytes

    report = {
        "report_schema_version": "phase1-calibration-v1",
        "created_at": datetime.now(UTC).isoformat(),
        "source_sha256": EXPECTED_SHA256,
        "slice_viewer_pages": list(CALIBRATION_VIEWER_PAGES),
        "slice_hash": hashlib.sha256(slice_path.read_bytes()).hexdigest()
        if slice_path.exists()
        else None,
        "machine": {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "logical_cpu_count": psutil.cpu_count(),
            "physical_cpu_count": psutil.cpu_count(logical=False),
            "total_memory_bytes": psutil.virtual_memory().total,
            "python": platform.python_version(),
        },
        "packages": package_versions(),
        "native": native,
        "docling": docling,
        "embeddings": embeddings,
        "qwen3": qwen3,
        "human_review": {
            "status": "pending",
            "minutes_by_layout_class": None,
            "table_cells_reviewed_per_hour": None,
            "correction_rate": None,
            "automatic_reconciliation_rate": None,
        },
        "forecast": {
            "status": "blocked_until_human_review_measurements",
            "contingency_percent": 25,
        },
        "total_automated_seconds": time.perf_counter() - started,
    }
    options.output.parent.mkdir(parents=True, exist_ok=True)
    options.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"Calibration measurements written to {options.output}; "
        "human review and forecast remain pending"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
