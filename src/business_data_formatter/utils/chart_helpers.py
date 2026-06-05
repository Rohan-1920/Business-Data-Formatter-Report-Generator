"""Helpers for chart column detection and large-dataset preparation."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.utils.date_helpers import is_likely_date_column


def get_numeric_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return numeric column names."""
    return [
        str(column)
        for column in dataframe.columns
        if pd.api.types.is_numeric_dtype(dataframe[column])
    ]


def get_categorical_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return categorical or low-cardinality object columns."""
    columns: list[str] = []
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_numeric_dtype(series):
            continue
        if pd.api.types.is_datetime64_any_dtype(series):
            continue
        if str(column).endswith("_was_missing") or str(column) == "_is_invalid":
            continue
        columns.append(str(column))
    return columns


def get_datetime_columns(dataframe: pd.DataFrame) -> list[str]:
    """Return columns that represent dates or times."""
    detected: list[str] = []
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_datetime64_any_dtype(series) or is_likely_date_column(
            str(column), series
        ):
            detected.append(str(column))
    return detected


def unique_count(series: pd.Series) -> int:
    """Count unique non-null values."""
    return int(series.dropna().nunique())


def prepare_working_frame(
    dataframe: pd.DataFrame,
    *,
    max_rows: int,
) -> tuple[pd.DataFrame, bool]:
    """
    Return a working dataframe for charting, sampling if very large.

    Returns:
        Tuple of (working frame, was_sampled)
    """
    if len(dataframe) <= max_rows:
        return dataframe.copy(), False
    sampled = dataframe.sample(n=max_rows, random_state=42)
    return sampled.reset_index(drop=True), True


def aggregate_for_chart(
    dataframe: pd.DataFrame,
    *,
    x_column: str,
    y_column: str | None,
    aggregation: str,
) -> pd.DataFrame:
    """Aggregate dataframe for bar/line charts."""
    if y_column is None:
        grouped = dataframe[x_column].value_counts().reset_index()
        grouped.columns = [x_column, "count"]
        return grouped

    working = dataframe[[x_column, y_column]].dropna()
    if aggregation == "count":
        return working.groupby(x_column, as_index=False).size().rename(columns={"size": y_column})
    if aggregation == "mean":
        return working.groupby(x_column, as_index=False)[y_column].mean()
    if aggregation == "median":
        return working.groupby(x_column, as_index=False)[y_column].median()
    return working.groupby(x_column, as_index=False)[y_column].sum()
