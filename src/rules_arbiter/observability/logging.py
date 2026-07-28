"""Structured JSON logging with conservative recursive redaction.

Application logs are machine-readable but privacy-safe by default. Redaction operates on key names
and recursively handles mappings and sequences, making it useful for exception metadata without
serializing raw requests, answers, source passages, credentials, or authorization headers.
"""

from __future__ import annotations

import logging
import sys
from collections.abc import Mapping
from typing import Any, cast

import structlog

SENSITIVE_KEYS = frozenset(
    {
        "answer",
        "api_key",
        "authorization",
        "cookie",
        "excerpt",
        "openai_api_key",
        "password",
        "question",
        "secret",
        "source_text",
        "token",
    }
)
REDACTED = "[REDACTED]"


def redact(value: Any, *, key: str | None = None) -> Any:
    """Return a log-safe copy while preserving useful non-content metadata."""

    normalized_key = key.casefold() if key else None
    if normalized_key and any(part in normalized_key for part in SENSITIVE_KEYS):
        return REDACTED
    if isinstance(value, Mapping):
        return {str(item_key): redact(item, key=str(item_key)) for item_key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [redact(item) for item in value]
    return value


def _redact_event(
    _logger: structlog.typing.WrappedLogger,
    _method_name: str,
    event_dict: structlog.typing.EventDict,
) -> structlog.typing.EventDict:
    """Structlog processor wrapper around the independently testable redactor."""

    return cast(structlog.typing.EventDict, redact(event_dict))


def configure_logging(level: str) -> None:
    """Configure stdlib and structlog once during application construction."""

    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=level, force=True)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            _redact_event,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(level)),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
