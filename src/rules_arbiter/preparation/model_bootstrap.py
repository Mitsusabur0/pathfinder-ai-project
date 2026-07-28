"""Opt-in bootstrap for a hash-pinned local embedding model.

This command is the only preparation step expected to need internet access. It refuses a symbolic or
missing revision because mutable model names would make embeddings irreproducible. The downloaded
files live in the ignored/model volume and never enter an application image.
"""

from __future__ import annotations

import os
import tomllib
from pathlib import Path


def main() -> int:
    """Download the reviewed E5 revision into the configured Hugging Face cache."""

    config = tomllib.loads(Path("config/models.toml").read_text(encoding="utf-8"))
    artifact_root = Path(
        os.environ.get(
            "RULES_ARBITER_DOCLING_ARTIFACTS_PATH",
            "model-cache/docling-artifacts",
        )
    )

    # Heavy/network dependencies are imported only inside the explicit bootstrap command.
    from huggingface_hub import snapshot_download
    from sentence_transformers import SentenceTransformer

    e5 = config["e5"]
    SentenceTransformer(e5["model_id"], revision=e5["revision"], trust_remote_code=False)
    for name in ("layout", "table"):
        repo_id = config["docling"][f"{name}_model_id"]
        revision = config["docling"][f"{name}_revision"]
        folder = artifact_root / repo_id.replace("/", "--")
        snapshot_download(repo_id=repo_id, revision=revision, local_dir=folder)

    if os.environ.get("RULES_ARBITER_BOOTSTRAP_QWEN", "false").casefold() == "true":
        qwen = config["qwen3"]
        SentenceTransformer(qwen["model_id"], revision=qwen["revision"], trust_remote_code=False)

    print("Bootstrapped immutable E5 and Docling artifacts from config/models.toml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
