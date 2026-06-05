"""Integration test: clean data then generate charts."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_clean_and_chart_pipeline(tmp_path) -> None:
    raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
    cleaned = ProcessingService().process(raw).dataframe

    analysis = AnalysisService()
    result = analysis.generate_charts(cleaned, output_dir=tmp_path)

    assert len(result.artifacts) >= 1
    assert result.output_dir.exists()
    png_files = list(result.output_dir.glob("*.png"))
    assert len(png_files) == len(result.artifacts)

    zip_bytes = analysis.export_charts_zip(result.artifacts)
    assert len(zip_bytes) > 100
