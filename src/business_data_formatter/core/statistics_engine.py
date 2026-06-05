"""Statistical analysis engine for reports."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.models.report_models import StatisticalSummary
from business_data_formatter.utils.chart_helpers import get_categorical_columns, get_numeric_columns


class StatisticsEngine:
    """Compute descriptive statistics for PDF and UI sections."""

    def summarize(self, dataframe: pd.DataFrame) -> StatisticalSummary:
        """Build a full statistical summary for the dataframe."""
        if dataframe.empty:
            return StatisticalSummary(row_count=0, column_count=0)

        numeric_cols = get_numeric_columns(dataframe)
        categorical_cols = get_categorical_columns(dataframe)

        numeric_stats: dict[str, dict[str, object]] = {}
        for column in numeric_cols:
            series = pd.to_numeric(dataframe[column], errors="coerce").dropna()
            if series.empty:
                continue
            numeric_stats[column] = {
                "count": int(series.count()),
                "mean": round(float(series.mean()), 4),
                "std": round(float(series.std()), 4) if len(series) > 1 else 0.0,
                "min": round(float(series.min()), 4),
                "25%": round(float(series.quantile(0.25)), 4),
                "50%": round(float(series.median()), 4),
                "75%": round(float(series.quantile(0.75)), 4),
                "max": round(float(series.max()), 4),
            }

        categorical_stats: dict[str, dict[str, object]] = {}
        for column in categorical_cols:
            series = dataframe[column].dropna().astype(str)
            if series.empty:
                continue
            top = series.value_counts().head(10)
            categorical_stats[column] = {
                "unique": int(series.nunique()),
                "top_values": {str(k): int(v) for k, v in top.items()},
            }

        missing_summary = {
            str(col): round(float(dataframe[col].isna().mean()) * 100, 2)
            for col in dataframe.columns
        }

        correlation_matrix = None
        if len(numeric_cols) >= 2:
            correlation_matrix = dataframe[numeric_cols].corr(numeric_only=True).round(3)

        return StatisticalSummary(
            row_count=len(dataframe),
            column_count=len(dataframe.columns),
            numeric_columns=numeric_cols,
            categorical_columns=categorical_cols,
            numeric_stats=numeric_stats,
            categorical_stats=categorical_stats,
            missing_summary=missing_summary,
            correlation_matrix=correlation_matrix,
        )
