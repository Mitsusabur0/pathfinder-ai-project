"""Run the complete deterministic local quality gate.

This learner-friendly wrapper gives contributors one command for the same checks expected in CI.
It invokes tools as subprocesses instead of importing their internals, so each tool behaves exactly
as it does when run independently. The script never runs tests marked ``live`` and has no network or
paid-provider side effects.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Sequence


def run(command: Sequence[str]) -> None:
    """Run one quality stage and stop immediately if it fails."""

    print(f"\n> {' '.join(command)}", flush=True)
    subprocess.run(command, check=True)


def main() -> int:
    """Execute formatting, lint, typing, and deterministic tests in review order."""

    python = sys.executable
    run([python, "-m", "ruff", "format", "--check", "."])
    run([python, "-m", "ruff", "check", "."])
    run([python, "-m", "mypy", "src", "tests"])
    run([python, "-m", "pytest", "-m", "not live"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
