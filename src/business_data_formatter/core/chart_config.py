"""Chart engine configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CHART_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "chart_defaults.yaml"


@dataclass(frozen=True)
class ChartConfig:
    """Configuration for chart generation and rendering."""

    max_charts: int = 6
    dpi: int = 150
    figwidth: float = 10.0
    figheight: float = 6.0
    style: str = "ggplot"
    title_fontsize: int = 14
    label_fontsize: int = 11
    max_categories_bar: int = 20
    max_categories_pie: int = 8
    max_line_points: int = 2000
    large_dataset_row_threshold: int = 5000
    aggregation_sample_rows: int = 10000
    color_palette: tuple[str, ...] = (
        "#2563EB",
        "#059669",
        "#D97706",
        "#DC2626",
        "#7C3AED",
        "#0891B2",
    )

    @property
    def figsize(self) -> tuple[float, float]:
        return (self.figwidth, self.figheight)

    @classmethod
    def from_yaml(cls, path: Path | None = None) -> ChartConfig:
        config_path = path or DEFAULT_CHART_CONFIG_PATH
        if not config_path.exists():
            return cls()

        with config_path.open("r", encoding="utf-8") as handle:
            raw: dict[str, Any] = yaml.safe_load(handle) or {}

        palette = tuple(raw.get("color_palette", cls().color_palette))
        return cls(
            max_charts=int(raw.get("max_charts", 6)),
            dpi=int(raw.get("dpi", 150)),
            figwidth=float(raw.get("figwidth", 10.0)),
            figheight=float(raw.get("figheight", 6.0)),
            style=str(raw.get("style", "ggplot")),
            title_fontsize=int(raw.get("title_fontsize", 14)),
            label_fontsize=int(raw.get("label_fontsize", 11)),
            max_categories_bar=int(raw.get("max_categories_bar", 20)),
            max_categories_pie=int(raw.get("max_categories_pie", 8)),
            max_line_points=int(raw.get("max_line_points", 2000)),
            large_dataset_row_threshold=int(raw.get("large_dataset_row_threshold", 5000)),
            aggregation_sample_rows=int(raw.get("aggregation_sample_rows", 10000)),
            color_palette=palette,
        )
