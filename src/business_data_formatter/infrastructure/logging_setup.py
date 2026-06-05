"""Application logging configuration."""

from __future__ import annotations

import logging
import sys
from pathlib import Path


def configure_logging(
    *,
    level: int = logging.INFO,
    log_file: Path | None = None,
) -> None:
    """Configure root and application loggers."""
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
        force=True,
    )

    logging.getLogger("business_data_formatter").setLevel(level)
