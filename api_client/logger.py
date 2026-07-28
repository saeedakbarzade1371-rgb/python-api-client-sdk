"""
Centralised logger factory for the API Client SDK.

All modules obtain their logger via get_logger().
Callers never configure handlers themselves — that responsibility belongs
to the application consuming the SDK (logging-HOWTO best-practice).
A NullHandler is attached once so records are silently discarded when the
consuming application has no logging configured.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import UTC, datetime
from typing import Any

from api_client.constants import EnvVar

_SDK_LOGGER_NAME = "api_client"

logging.getLogger(_SDK_LOGGER_NAME).addHandler(logging.NullHandler())


class _StructuredFormatter(logging.Formatter):
    """JSON formatter that emits one JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info and record.exc_info[1]:
            log_entry["exception"] = self.formatException(record.exc_info)
        # Include extra fields if they were passed via a LoggerAdapter.
        extra = getattr(record, "extra_fields", None)
        if extra:
            log_entry.update(extra)
        return json.dumps(log_entry, default=str)


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a child logger scoped to the SDK namespace."""
    if name is None:
        return logging.getLogger(_SDK_LOGGER_NAME)
    return logging.getLogger(f"{_SDK_LOGGER_NAME}.{name}")


def configure_default_logging(
    level: int | str | None = None,
    *,
    structured: bool = False,
) -> None:
    """Enable human‑readable or structured console output.

    Args:
        level: A logging level constant or string name.
               Defaults to the LOG_LEVEL env-var, or INFO.
        structured: If True, logs are written as JSON lines.
    """
    if level is None:
        level = os.environ.get(EnvVar.LOG_LEVEL, "INFO").upper()

    root = logging.getLogger(_SDK_LOGGER_NAME)
    root.setLevel(level)

    # Remove any previously attached non‑NullHandler StreamHandlers.
    for h in list(root.handlers):
        if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.NullHandler):
            root.removeHandler(h)

    handler = logging.StreamHandler(sys.stderr)
    if structured:
        handler.setFormatter(_StructuredFormatter())
    else:
        handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%dT%H:%M:%S",
            )
        )
    root.addHandler(handler)
