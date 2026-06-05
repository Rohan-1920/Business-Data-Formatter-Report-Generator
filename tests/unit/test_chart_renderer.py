"""Unit tests for chart renderer."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.infrastructure.chart_renderer import ChartRenderer
from business_data_formatter.models.chart_models import ChartSpec
from business_data_formatter.models.enums import ChartType


def test_render_bar_chart_png_bytes() -> None:
    df = pd.DataFrame({"region": ["A", "B", "A"], "amount": [10, 20, 15]})
    spec = ChartSpec(
        chart_type=ChartType.BAR,
        title="Amount by Region",
        x_column="region",
        y_column="amount",
        aggregation="sum",
    )
    artifact = ChartRenderer().render(spec, df)
    assert artifact.image_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    assert artifact.width_px > 0


def test_render_pie_chart() -> None:
    df = pd.DataFrame({"region": ["North", "South", "East"]})
    spec = ChartSpec(
        chart_type=ChartType.PIE,
        title="Region Split",
        x_column="region",
        aggregation="count",
    )
    artifact = ChartRenderer().render(spec, df)
    assert len(artifact.image_bytes) > 1000


def test_render_line_chart(tmp_path) -> None:
    df = pd.DataFrame(
        {
            "order_date": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "amount": [100, 150, 120],
        }
    )
    spec = ChartSpec(
        chart_type=ChartType.LINE,
        title="Amount Trend",
        x_column="order_date",
        y_column="amount",
        aggregation="sum",
    )
    output = tmp_path / "line.png"
    artifact = ChartRenderer().render(spec, df, output_path=output)
    assert output.exists()
    assert artifact.file_path == output
