"""Date column detection and standardization."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.utils.date_helpers import detect_date_columns, parse_dates_series


def standardize_date_columns(
    dataframe: pd.DataFrame,
    *,
    columns: list[str] | None = None,
    auto_detect: bool = True,
    target_format: str = "%Y-%m-%d",
) -> tuple[pd.DataFrame, list[str], list[str]]:
    """
    Standardize date columns to a consistent string format.

    Returns:
        Tuple of (dataframe, standardized_columns, warnings)
    """
    result = dataframe.copy()
    warnings: list[str] = []

    if columns is None and auto_detect:
        target_columns = detect_date_columns(result)
    elif columns is None:
        target_columns = []
    else:
        target_columns = [col for col in columns if col in result.columns]

    standardized: list[str] = []
    for column in target_columns:
        parsed, unparseable = parse_dates_series(result[column], target_format=target_format)
        result[column] = parsed
        standardized.append(column)
        if unparseable > 0:
            warnings.append(
                f"Column '{column}': {unparseable} date value(s) parse nahi ho sakin."
            )

    return result, standardized, warnings
