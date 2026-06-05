"""Date detection and parsing helpers."""

from __future__ import annotations

import re
from typing import Iterable

import pandas as pd

_DATE_NAME_HINTS = ("date", "time", "dob", "created", "updated", "timestamp", "day")
_ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}")
_SLASH_DATE_PATTERN = re.compile(r"^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}$")


def is_likely_date_column(column_name: str, series: pd.Series) -> bool:
    """Heuristic check whether a column contains date-like values."""
    name_hint = any(hint in column_name.lower() for hint in _DATE_NAME_HINTS)
    if pd.api.types.is_datetime64_any_dtype(series):
        return True

    non_null = series.dropna()
    if non_null.empty:
        return name_hint

    sample = non_null.astype(str).str.strip().head(50)
    parseable_ratio = sample.apply(_looks_like_date_string).mean()
    return name_hint or parseable_ratio >= 0.6


def detect_date_columns(dataframe: pd.DataFrame, columns: Iterable[str] | None = None) -> list[str]:
    """Return columns that appear to contain dates."""
    candidates = list(columns) if columns is not None else list(dataframe.columns)
    detected: list[str] = []
    for column in candidates:
        if column not in dataframe.columns:
            continue
        if is_likely_date_column(str(column), dataframe[column]):
            detected.append(str(column))
    return detected


def parse_dates_series(series: pd.Series, *, target_format: str = "%Y-%m-%d") -> tuple[pd.Series, int]:
    """
    Parse a series to standardized date strings.

    Returns:
        Tuple of (parsed series, unparseable count)
    """
    if pd.api.types.is_datetime64_any_dtype(series):
        parsed = series.dt.strftime(target_format)
        return parsed, 0

    working = series.astype("string")
    parsed = pd.to_datetime(working, errors="coerce", dayfirst=False, utc=False)
    originally_present = series.notna()
    failed = originally_present & parsed.isna()
    unparseable = int(failed.sum())
    formatted = parsed.dt.strftime(target_format)
    return formatted, unparseable


def _looks_like_date_string(value: str) -> bool:
    if not value or value.lower() in {"nan", "none", "null"}:
        return False
    if _ISO_DATE_PATTERN.match(value):
        return True
    if _SLASH_DATE_PATTERN.match(value):
        return True
    try:
        pd.to_datetime(value, errors="raise", dayfirst=False)
        return True
    except (ValueError, TypeError):
        return False
