"""Data cleaning result models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd


@dataclass
class StageLog:
    """Log entry for a single pipeline stage."""

    name: str
    status: str
    rows_in: int
    rows_out: int
    duration_ms: float = 0.0
    details: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


@dataclass
class InvalidRecordReport:
    """Summary of invalid or suspicious records detected."""

    invalid_row_count: int = 0
    invalid_row_indices: list[int] = field(default_factory=list)
    issues_by_column: dict[str, int] = field(default_factory=dict)
    flagged_column: str | None = "_is_invalid"
    details: list[str] = field(default_factory=list)


@dataclass
class CleaningResult:
    """Complete output from the data cleaning pipeline."""

    dataframe: pd.DataFrame
    original_row_count: int
    cleaned_row_count: int
    duplicates_removed: int = 0
    empty_rows_removed: int = 0
    columns_normalized: int = 0
    cells_trimmed: int = 0
    numeric_columns_converted: list[str] = field(default_factory=list)
    date_columns_standardized: list[str] = field(default_factory=list)
    missing_values_handled: dict[str, Any] = field(default_factory=dict)
    invalid_records: InvalidRecordReport = field(default_factory=InvalidRecordReport)
    stages: list[StageLog] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    duration_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "original_row_count": self.original_row_count,
            "cleaned_row_count": self.cleaned_row_count,
            "duplicates_removed": self.duplicates_removed,
            "empty_rows_removed": self.empty_rows_removed,
            "columns_normalized": self.columns_normalized,
            "cells_trimmed": self.cells_trimmed,
            "numeric_columns_converted": self.numeric_columns_converted,
            "date_columns_standardized": self.date_columns_standardized,
            "missing_values_handled": self.missing_values_handled,
            "invalid_row_count": self.invalid_records.invalid_row_count,
            "warnings": self.warnings,
            "duration_ms": self.duration_ms,
            "stages": [
                {
                    "name": stage.name,
                    "status": stage.status,
                    "rows_in": stage.rows_in,
                    "rows_out": stage.rows_out,
                    "duration_ms": stage.duration_ms,
                    "details": stage.details,
                    "warnings": stage.warnings,
                }
                for stage in self.stages
            ],
        }
