"""Unit tests for PDF generator."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.infrastructure.pdf_generator import ReportLabPDFGenerator
from business_data_formatter.models.cleaning_models import CleaningResult
from business_data_formatter.models.report_models import ReportConfig, ReportContext
from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_generate_pdf_report(tmp_path) -> None:
    raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
    cleaned = ProcessingService().process(raw)
    charts = AnalysisService().generate_charts(cleaned.dataframe)

    context = ReportContext(
        dataframe=cleaned.dataframe,
        cleaning_result=cleaned,
        chart_artifacts=charts.artifacts,
        recommendations=["Test recommendation"],
    )

    output = tmp_path / "report.pdf"
    artifact = ReportLabPDFGenerator(ReportConfig()).generate(context, output_path=output)

    assert output.exists()
    assert artifact.pdf_bytes[:4] == b"%PDF"
    assert artifact.page_count >= 2
    assert len(artifact.pdf_bytes) > 5000


def test_pdf_requires_data() -> None:
    context = ReportContext(dataframe=pd.DataFrame())
    try:
        ReportLabPDFGenerator().generate(context)
        raised = False
    except Exception:
        raised = True
    assert raised
