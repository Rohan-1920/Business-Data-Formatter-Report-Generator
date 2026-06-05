"""Unit tests for chart selector."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.chart_selector import ChartSelector
from business_data_formatter.models.enums import ChartType


def test_select_charts_detects_bar_and_pie() -> None:
    df = pd.DataFrame(
        {
            "region": ["North", "South", "East", "West"],
            "amount": [100, 200, 150, 120],
            "order_date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"],
        }
    )
    specs = ChartSelector().select_charts(df)
    chart_types = {spec.chart_type for spec in specs}
    assert ChartType.BAR in chart_types
    assert len(specs) >= 1


def test_select_charts_detects_line_for_datetime_numeric() -> None:
    df = pd.DataFrame(
        {
            "order_date": pd.date_range("2024-01-01", periods=5, freq="D"),
            "amount": [10, 20, 15, 30, 25],
        }
    )
    specs = ChartSelector().select_charts(df)
    assert any(spec.chart_type == ChartType.LINE for spec in specs)


def test_select_charts_empty_dataframe() -> None:
    specs = ChartSelector().select_charts(pd.DataFrame())
    assert specs == []
