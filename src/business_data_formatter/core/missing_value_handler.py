"""Missing value analysis and handling."""

from __future__ import annotations

from typing import Any

import pandas as pd

from business_data_formatter.models.enums import MissingStrategy


def analyze_missing_values(dataframe: pd.DataFrame) -> dict[str, float]:
    """Return missing ratio per column."""
    if dataframe.empty:
        return {}
    return {str(col): float(dataframe[col].isna().mean()) for col in dataframe.columns}


def handle_missing_values(
    dataframe: pd.DataFrame,
    *,
    strategy: MissingStrategy = MissingStrategy.AUTO,
    numeric_fill: str = "median",
    categorical_fill: str = "mode",
    max_missing_ratio_for_drop_column: float = 0.5,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Handle missing values using the selected strategy.

    AUTO:
      - Drop columns with missing ratio above threshold
      - Fill numeric columns with median
      - Fill categorical columns with mode
      - Add *_was_missing flag columns for filled values
    """
    if dataframe.empty:
        return dataframe.copy(), {"strategy": strategy.value, "actions": []}

    result = dataframe.copy()
    actions: list[dict[str, Any]] = []
    missing_before = int(result.isna().sum().sum())

    if strategy == MissingStrategy.DROP_ROWS:
        before_rows = len(result)
        result = result.dropna()
        actions.append(
            {
                "action": "drop_rows",
                "rows_removed": before_rows - len(result),
            }
        )
        return result.reset_index(drop=True), {
            "strategy": strategy.value,
            "missing_before": missing_before,
            "missing_after": int(result.isna().sum().sum()),
            "actions": actions,
        }

    columns_to_drop: list[str] = []
    for column in result.columns:
        missing_ratio = float(result[column].isna().mean())
        if missing_ratio > max_missing_ratio_for_drop_column:
            columns_to_drop.append(str(column))

    if columns_to_drop:
        result = result.drop(columns=columns_to_drop)
        actions.append({"action": "drop_columns", "columns": columns_to_drop})

    effective_strategy = strategy
    if strategy == MissingStrategy.AUTO:
        effective_strategy = MissingStrategy.FILL

    if effective_strategy in {MissingStrategy.FILL, MissingStrategy.FLAG, MissingStrategy.AUTO}:
        for column in list(result.columns):
            if column.endswith("_was_missing"):
                continue
            missing_mask = result[column].isna()
            if not missing_mask.any():
                continue

            if strategy == MissingStrategy.FLAG:
                flag_col = f"{column}_was_missing"
                result[flag_col] = missing_mask.astype(int)
                actions.append(
                    {
                        "action": "flag_only",
                        "column": str(column),
                        "flagged_count": int(missing_mask.sum()),
                    }
                )
                continue

            if pd.api.types.is_numeric_dtype(result[column]):
                fill_value = _numeric_fill_value(result[column], numeric_fill)
                result[column] = result[column].fillna(fill_value)
                actions.append(
                    {
                        "action": "fill_numeric",
                        "column": str(column),
                        "fill_value": fill_value,
                        "filled_count": int(missing_mask.sum()),
                    }
                )
                if strategy == MissingStrategy.AUTO:
                    flag_col = f"{column}_was_missing"
                    result[flag_col] = missing_mask.astype(int)
            else:
                fill_value = _categorical_fill_value(result[column], categorical_fill)
                result[column] = result[column].fillna(fill_value)
                actions.append(
                    {
                        "action": "fill_categorical",
                        "column": str(column),
                        "fill_value": fill_value,
                        "filled_count": int(missing_mask.sum()),
                    }
                )
                if strategy == MissingStrategy.AUTO:
                    flag_col = f"{column}_was_missing"
                    result[flag_col] = missing_mask.astype(int)

    missing_after = int(result.isna().sum().sum())
    return result.reset_index(drop=True), {
        "strategy": strategy.value,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "actions": actions,
    }


def _numeric_fill_value(series: pd.Series, method: str) -> float:
    clean = series.dropna()
    if clean.empty:
        return 0.0
    if method == "mean":
        return float(clean.mean())
    if method == "min":
        return float(clean.min())
    if method == "max":
        return float(clean.max())
    return float(clean.median())


def _categorical_fill_value(series: pd.Series, method: str) -> str:
    clean = series.dropna().astype(str)
    if clean.empty:
        return "Unknown"
    if method == "first":
        return str(clean.iloc[0])
    mode = clean.mode()
    if mode.empty:
        return "Unknown"
    return str(mode.iloc[0])
