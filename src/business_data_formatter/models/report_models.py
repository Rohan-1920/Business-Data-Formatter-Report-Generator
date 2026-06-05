"""PDF report models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from business_data_formatter.models.chart_models import ChartArtifact
from business_data_formatter.models.cleaning_models import CleaningResult
from business_data_formatter.models.upload_metadata import UploadMetadata


@dataclass(frozen=True)
class ReportConfig:
    """Configuration for PDF report generation."""

    title: str = "Data Processing Report"
    company_name: str = "Business Data Formatter"
    author: str = "Automated Report Generator"
    include_executive_summary: bool = True
    include_dataset_summary: bool = True
    include_statistical_analysis: bool = True
    include_charts: bool = True
    include_recommendations: bool = True
    include_data_sample: bool = True
    sample_rows: int = 15
    primary_color: str = "#1E3A5F"
    accent_color: str = "#2563EB"
    footer_text: str = "Confidential — Generated automatically."

    @classmethod
    def from_yaml(cls, path: Path | None = None) -> ReportConfig:
        from business_data_formatter.core.report_config import load_report_config

        return load_report_config(path)


@dataclass
class StatisticalSummary:
    """Computed statistics for report sections."""

    row_count: int
    column_count: int
    numeric_columns: list[str] = field(default_factory=list)
    categorical_columns: list[str] = field(default_factory=list)
    numeric_stats: dict[str, dict[str, Any]] = field(default_factory=dict)
    categorical_stats: dict[str, dict[str, Any]] = field(default_factory=dict)
    missing_summary: dict[str, float] = field(default_factory=dict)
    correlation_matrix: pd.DataFrame | None = None


@dataclass
class ReportContext:
    """All dynamic content required to build a PDF report."""

    dataframe: pd.DataFrame
    cleaning_result: CleaningResult | None = None
    statistical_summary: StatisticalSummary | None = None
    chart_artifacts: list[ChartArtifact] = field(default_factory=list)
    upload_metadata: UploadMetadata | None = None
    recommendations: list[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class ReportArtifact:
    """Generated PDF report output."""

    file_path: Path | None = None
    pdf_bytes: bytes = b""
    page_count: int = 0
    title: str = ""
