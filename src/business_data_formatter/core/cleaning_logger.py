"""Structured logging for data cleaning pipeline stages."""

from __future__ import annotations

import logging
import time
from typing import Any

from business_data_formatter.models.cleaning_models import StageLog

logger = logging.getLogger("business_data_formatter.cleaning")


class CleaningLogger:
    """Collect stage logs and emit structured logging messages."""

    def __init__(self) -> None:
        self.stages: list[StageLog] = []
        self.warnings: list[str] = []
        self._stage_start: float | None = None
        self._current_stage: str | None = None
        self._stage_warnings: list[str] = []

    def start_stage(self, name: str, *, rows_in: int) -> None:
        self._current_stage = name
        self._stage_start = time.perf_counter()
        self._stage_warnings = []
        logger.info("Stage started: %s (rows_in=%s)", name, rows_in)

    def warn(self, message: str) -> None:
        self._stage_warnings.append(message)
        self.warnings.append(message)
        logger.warning(message)

    def end_stage(
        self,
        *,
        rows_out: int,
        status: str = "success",
        **details: Any,
    ) -> StageLog:
        if self._current_stage is None or self._stage_start is None:
            raise RuntimeError("end_stage called without start_stage.")

        duration_ms = (time.perf_counter() - self._stage_start) * 1000
        rows_in = int(details.pop("rows_in", rows_out))

        stage = StageLog(
            name=self._current_stage,
            status=status,
            rows_in=rows_in,
            rows_out=rows_out,
            duration_ms=round(duration_ms, 2),
            details=details,
            warnings=list(self._stage_warnings),
        )
        self.stages.append(stage)
        logger.info(
            "Stage completed: %s status=%s rows_in=%s rows_out=%s duration_ms=%.2f",
            stage.name,
            stage.status,
            stage.rows_in,
            stage.rows_out,
            stage.duration_ms,
        )
        self._current_stage = None
        self._stage_start = None
        self._stage_warnings = []
        return stage
