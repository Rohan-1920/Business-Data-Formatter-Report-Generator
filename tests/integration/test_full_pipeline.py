"""Full system integration test: upload → clean → charts → PDF → export."""

from __future__ import annotations

from pathlib import Path

import pytest

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService
from business_data_formatter.services.upload_service import UploadService
from business_data_formatter.utils.path_helpers import generate_session_id

pytestmark = [pytest.mark.integration]

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_full_pipeline_produces_all_artifacts(
    upload_service: UploadService, sample_csv_bytes: bytes, tmp_path: Path
) -> None:
    session_id = generate_session_id()
    uploaded = upload_service.upload(
        session_id=session_id,
        filename="sample.csv",
        file_bytes=sample_csv_bytes,
    )

    cleaned = ProcessingService().process(uploaded.dataframe)
    charts = AnalysisService().generate_charts(
        cleaned.dataframe,
        output_dir=tmp_path / session_id / "charts",
    )
    report = ReportService().build_report(
        cleaned.dataframe,
        cleaning_result=cleaned,
        chart_result=charts,
        output_path=tmp_path / session_id / "reports" / "data_report.pdf",
    )
    zip_bytes = AnalysisService().export_charts_zip(charts.artifacts)

    assert uploaded.metadata.row_count == 5
    assert cleaned.cleaned_row_count == 4
    assert len(charts.artifacts) >= 1
    assert (tmp_path / session_id / "reports" / "data_report.pdf").exists()
    assert report.pdf_bytes[:4] == b"%PDF"
    assert zip_bytes[:2] == b"PK"
