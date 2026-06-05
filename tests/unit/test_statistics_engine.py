"""Unit tests for statistics engine."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.statistics_engine import StatisticsEngine


def test_summarize_numeric_and_categorical() -> None:
    df = pd.DataFrame(
        {
            "amount": [100, 200, None],
            "region": ["North", "South", "North"],
        }
    )
    summary = StatisticsEngine().summarize(df)
    assert summary.row_count == 3
    assert "amount" in summary.numeric_stats
    assert "region" in summary.categorical_stats
    assert summary.missing_summary["amount"] > 0
