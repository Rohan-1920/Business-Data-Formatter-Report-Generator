"""Numeric type inference and conversion."""

from __future__ import annotations

import pandas as pd


def convert_numeric_columns(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Attempt to convert object columns to numeric where possible.

    Uses pandas vectorized conversion for performance.
    """
    result = dataframe.copy()
    converted: list[str] = []

    for column in result.columns:
        if pd.api.types.is_numeric_dtype(result[column]):
            continue

        series = result[column]
        if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
            continue

        cleaned = series.astype("string").str.replace(",", "", regex=False).str.strip()
        numeric = pd.to_numeric(cleaned, errors="coerce")
        non_null_original = series.notna().sum()
        if non_null_original == 0:
            continue

        successfully_parsed = numeric.notna().sum()
        ratio = successfully_parsed / non_null_original
        if ratio >= 0.75:
            result[column] = numeric
            converted.append(str(column))

    return result, converted
