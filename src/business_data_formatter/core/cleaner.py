"""Basic dataframe cleaning: columns, whitespace, empty rows."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

_COLUMN_NAME_PATTERN = re.compile(r"[^0-9a-zA-Z_]+")


def normalize_column_names(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Normalize column names to snake_case-like lowercase identifiers."""
    renamed = 0
    new_columns: list[str] = []
    seen: dict[str, int] = {}

    for column in dataframe.columns:
        raw = str(column).strip().lower()
        normalized = _COLUMN_NAME_PATTERN.sub("_", raw)
        normalized = re.sub(r"_+", "_", normalized).strip("_") or "column"

        if normalized in seen:
            seen[normalized] += 1
            normalized = f"{normalized}_{seen[normalized]}"
        else:
            seen[normalized] = 0

        if normalized != column:
            renamed += 1
        new_columns.append(normalized)

    result = dataframe.copy()
    result.columns = new_columns
    return result, renamed


def trim_whitespace(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Trim leading/trailing whitespace from string columns."""
    result = dataframe.copy()
    trimmed_cells = 0

    object_columns = result.select_dtypes(include=["object", "string"]).columns
    for column in object_columns:
        series = result[column]
        as_string = series.astype("string")
        stripped = as_string.str.strip()
        changed_mask = as_string.notna() & (as_string != stripped)
        trimmed_cells += int(changed_mask.sum())
        result[column] = stripped

    return result, trimmed_cells


def remove_empty_rows(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove rows where all values are null or blank strings."""
    if dataframe.empty:
        return dataframe.copy(), 0

    working = dataframe.copy()
    object_columns = working.select_dtypes(include=["object", "string"]).columns
    for column in object_columns:
        working[column] = working[column].replace(r"^\s*$", np.nan, regex=True)

    non_empty_mask = working.notna().any(axis=1)
    removed = int((~non_empty_mask).sum())
    return dataframe.loc[non_empty_mask].copy(), removed
