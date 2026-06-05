"""Domain enums."""

from __future__ import annotations

from enum import Enum


class FileType(str, Enum):
    """Supported upload file types."""

    CSV = "csv"
    XLSX = "xlsx"
    UNKNOWN = "unknown"

    @classmethod
    def from_extension(cls, extension: str) -> FileType:
        normalized = extension.lower().lstrip(".")
        if normalized == "csv":
            return cls.CSV
        if normalized == "xlsx":
            return cls.XLSX
        return cls.UNKNOWN


class MissingStrategy(str, Enum):
    """Strategies for handling missing values."""

    AUTO = "auto"
    DROP_ROWS = "drop_rows"
    FILL = "fill"
    FLAG = "flag"


class DuplicateKeepStrategy(str, Enum):
    """Which duplicate row to keep."""

    FIRST = "first"
    LAST = "last"


class ChartType(str, Enum):
    """Supported chart types."""

    BAR = "bar"
    PIE = "pie"
    LINE = "line"
