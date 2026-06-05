"""Unit tests for report service."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_build_report_full_pipeline(tmp_path) -> None:
    raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
    cleaned = ProcessingService().process(raw)
    charts = AnalysisService().generate_charts(cleaned.dataframe)

    service = ReportService()
    artifact = service.build_report(
        cleaned.dataframe,
        cleaning_result=cleaned,
        chart_result=charts,
        output_path=tmp_path / "data_report.pdf",
    )

    assert artifact.pdf_bytes[:4] == b"%PDF"
    assert len(service.build_recommendations(dataframe=cleaned.dataframe, cleaning_result=cleaned)) >= 1
