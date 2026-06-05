"""Chart generation models."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from business_data_formatter.models.enums import ChartType


@dataclass(frozen=True)
class ChartSpec:
    """Specification for a single chart to render."""

    chart_type: ChartType
    title: str
    x_column: str | None = None
    y_column: str | None = None
    aggregation: str = "sum"
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "chart_type": self.chart_type.value,
            "title": self.title,
            "x_column": self.x_column,
            "y_column": self.y_column,
            "aggregation": self.aggregation,
            "reason": self.reason,
        }


@dataclass
class ChartArtifact:
    """Rendered chart output."""

    spec: ChartSpec
    file_path: Path | None = None
    image_bytes: bytes = b""
    width_px: int = 0
    height_px: int = 0

    @property
    def filename(self) -> str:
        safe_title = "".join(char if char.isalnum() else "_" for char in self.spec.title.lower())
        return f"{self.spec.chart_type.value}_{safe_title}.png"


@dataclass
class ChartGenerationResult:
    """Result of chart generation for a dataframe."""

    artifacts: list[ChartArtifact] = field(default_factory=list)
    specs: list[ChartSpec] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    output_dir: Path | None = None
    duration_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "chart_count": len(self.artifacts),
            "warnings": self.warnings,
            "duration_ms": self.duration_ms,
            "charts": [artifact.spec.to_dict() for artifact in self.artifacts],
        }
