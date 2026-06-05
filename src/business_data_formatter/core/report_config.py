"""Report configuration loader."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from business_data_formatter.models.report_models import ReportConfig

DEFAULT_REPORT_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "report_template.yaml"


def load_report_config(path: Path | None = None) -> ReportConfig:
    """Load report configuration from YAML."""
    config_path = path or DEFAULT_REPORT_CONFIG_PATH
    if not config_path.exists():
        return ReportConfig()

    with config_path.open("r", encoding="utf-8") as handle:
        raw: dict[str, Any] = yaml.safe_load(handle) or {}

    defaults = ReportConfig()
    return ReportConfig(
        title=str(raw.get("title", defaults.title)),
        company_name=str(raw.get("company_name", defaults.company_name)),
        author=str(raw.get("author", defaults.author)),
        include_executive_summary=bool(raw.get("include_executive_summary", defaults.include_executive_summary)),
        include_dataset_summary=bool(raw.get("include_dataset_summary", defaults.include_dataset_summary)),
        include_statistical_analysis=bool(
            raw.get("include_statistical_analysis", defaults.include_statistical_analysis)
        ),
        include_charts=bool(raw.get("include_charts", defaults.include_charts)),
        include_recommendations=bool(raw.get("include_recommendations", defaults.include_recommendations)),
        include_data_sample=bool(raw.get("include_data_sample", defaults.include_data_sample)),
        sample_rows=int(raw.get("sample_rows", defaults.sample_rows)),
        primary_color=str(raw.get("primary_color", defaults.primary_color)),
        accent_color=str(raw.get("accent_color", defaults.accent_color)),
        footer_text=str(raw.get("footer_text", defaults.footer_text)),
    )
