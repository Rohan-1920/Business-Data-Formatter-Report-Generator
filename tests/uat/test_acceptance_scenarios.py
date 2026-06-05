"""Automated User Acceptance Test scenarios (UAT-01 through UAT-07)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService
from business_data_formatter.services.upload_service import UploadService
from business_data_formatter.utils.exceptions import InvalidFileTypeError
from business_data_formatter.utils.path_helpers import generate_session_id

pytestmark = [pytest.mark.uat]

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


class TestUAT01CsvUpload:
    """UAT-01: Valid CSV upload and metadata."""

    def test_csv_upload_success(self, upload_service: UploadService, sample_csv_bytes: bytes) -> None:
        result = upload_service.upload(
            session_id=generate_session_id(),
            filename="sample.csv",
            file_bytes=sample_csv_bytes,
        )
        assert result.metadata.row_count == 5
        assert result.metadata.column_count == 4
        assert result.dataframe is not None
        assert len(result.dataframe) == 5


class TestUAT02ExcelUpload:
    """UAT-02: Valid Excel upload."""

    def test_xlsx_upload_success(self, upload_service: UploadService, sample_xlsx_bytes: bytes) -> None:
        result = upload_service.upload(
            session_id=generate_session_id(),
            filename="sample.xlsx",
            file_bytes=sample_xlsx_bytes,
        )
        assert result.metadata.file_type.value == "xlsx"
        assert result.metadata.row_count >= 1


class TestUAT03InvalidFiles:
    """UAT-03: Invalid files rejected with clear errors."""

    def test_pdf_rejected(self, upload_service: UploadService) -> None:
        with pytest.raises(InvalidFileTypeError) as exc_info:
            upload_service.upload(
                session_id=generate_session_id(),
                filename="bad.pdf",
                file_bytes=b"%PDF",
            )
        assert exc_info.value.message


class TestUAT04DataCleaning:
    """UAT-04: Cleaning improves messy business data."""

    def test_messy_sales_cleaned(self) -> None:
        raw = pd.read_csv(FIXTURES_DIR / "messy_sales.csv")
        result = ProcessingService().process(raw)
        assert result.duplicates_removed >= 1 or result.empty_rows_removed >= 1
        assert result.cleaned_row_count < result.original_row_count
        assert result.cleaned_row_count >= 1


class TestUAT05Charts:
    """UAT-05: Charts generated for business sample."""

    def test_charts_for_sample_data(self) -> None:
        raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
        cleaned = ProcessingService().process(raw)
        charts = AnalysisService().generate_charts(cleaned.dataframe)
        assert len(charts.artifacts) >= 1
        assert all(len(a.image_bytes) > 100 for a in charts.artifacts)


class TestUAT06PdfReport:
    """UAT-06: PDF report with embedded content."""

    def test_pdf_all_sections(self, tmp_path: Path) -> None:
        raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
        cleaned = ProcessingService().process(raw)
        charts = AnalysisService().generate_charts(cleaned.dataframe)
        artifact = ReportService().build_report(
            cleaned.dataframe,
            cleaning_result=cleaned,
            chart_result=charts,
            output_path=tmp_path / "uat_report.pdf",
        )
        assert artifact.pdf_bytes[:4] == b"%PDF"
        assert artifact.page_count >= 2
        assert len(artifact.pdf_bytes) > 10_000


class TestUAT07FullPipeline:
    """UAT-07: End-to-end pipeline without failure."""

    def test_upload_clean_chart_report(
        self, upload_service: UploadService, sample_csv_bytes: bytes, tmp_path: Path
    ) -> None:
        uploaded = upload_service.upload(
            session_id=generate_session_id(),
            filename="sample.csv",
            file_bytes=sample_csv_bytes,
        )
        cleaned = ProcessingService().process(uploaded.dataframe)
        charts = AnalysisService().generate_charts(cleaned.dataframe, output_dir=tmp_path / "charts")
        report = ReportService().build_report(
            cleaned.dataframe,
            cleaning_result=cleaned,
            chart_result=charts,
            output_path=tmp_path / "final_report.pdf",
        )
        assert (tmp_path / "final_report.pdf").exists()
        assert len(charts.artifacts) >= 1
        assert report.page_count >= 2
