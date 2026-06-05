"""End-to-end: upload data → clean → charts → PDF."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_full_report_pipeline(tmp_path) -> None:
    raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
    cleaned = ProcessingService().process(raw)
    charts = AnalysisService().generate_charts(cleaned.dataframe, output_dir=tmp_path / "charts")

    report = ReportService().build_report(
        cleaned.dataframe,
        cleaning_result=cleaned,
        chart_result=charts,
        output_path=tmp_path / "reports" / "data_report.pdf",
    )

    assert (tmp_path / "reports" / "data_report.pdf").exists()
    assert report.page_count >= 3
    assert len(charts.artifacts) >= 1
