"""Performance tests against documented SLAs."""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import pytest

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService
from business_data_formatter.services.upload_service import UploadService
from business_data_formatter.core.loader import DataLoader
from business_data_formatter.infrastructure.storage.local_storage import LocalStorage
from business_data_formatter.utils.path_helpers import generate_session_id

pytestmark = [pytest.mark.performance, pytest.mark.slow]

ROW_COUNT = 5000
SLA_UPLOAD_SECONDS = 8.0
SLA_CLEAN_SECONDS = 15.0
SLA_CHART_SECONDS = 20.0
SLA_PDF_SECONDS = 35.0
SLA_E2E_SECONDS = 50.0


@pytest.fixture(scope="module")
def large_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "customer": [f"Cust_{i % 200}" for i in range(ROW_COUNT)],
            "amount": [float(i % 1000) for i in range(ROW_COUNT)],
            "order_date": pd.date_range("2023-01-01", periods=ROW_COUNT, freq="h").astype(str),
            "region": [["North", "South", "East", "West"][i % 4] for i in range(ROW_COUNT)],
        }
    )


@pytest.fixture(scope="module")
def large_csv_bytes(large_dataframe: pd.DataFrame, tmp_path_factory) -> bytes:
    path = tmp_path_factory.mktemp("perf") / "large.csv"
    large_dataframe.to_csv(path, index=False)
    return path.read_bytes()


def test_performance_upload_parse(
    large_csv_bytes: bytes, temp_output_dir: Path
) -> None:
    service = UploadService(
        storage=LocalStorage(temp_output_dir),
        loader=DataLoader(),
        allowed_extensions=(".csv", ".xlsx"),
        max_file_size_bytes=50 * 1024 * 1024,
        max_rows=100_000,
        max_columns=100,
    )
    start = time.perf_counter()
    result = service.upload(
        session_id=generate_session_id(),
        filename="large.csv",
        file_bytes=large_csv_bytes,
    )
    elapsed = time.perf_counter() - start
    assert result.metadata.row_count == ROW_COUNT
    assert elapsed < SLA_UPLOAD_SECONDS, f"Upload took {elapsed:.2f}s"


def test_performance_cleaning_pipeline(large_dataframe: pd.DataFrame) -> None:
    start = time.perf_counter()
    result = ProcessingService().process(large_dataframe)
    elapsed = time.perf_counter() - start
    assert result.cleaned_row_count > 0
    assert elapsed < SLA_CLEAN_SECONDS, f"Cleaning took {elapsed:.2f}s"


def test_performance_chart_generation(large_dataframe: pd.DataFrame) -> None:
    cleaned = ProcessingService().process(large_dataframe)
    start = time.perf_counter()
    chart_result = AnalysisService().generate_charts(cleaned.dataframe)
    elapsed = time.perf_counter() - start
    assert len(chart_result.artifacts) >= 1
    assert elapsed < SLA_CHART_SECONDS, f"Charts took {elapsed:.2f}s"


def test_performance_pdf_report(large_dataframe: pd.DataFrame, tmp_path: Path) -> None:
    cleaned = ProcessingService().process(large_dataframe)
    charts = AnalysisService().generate_charts(cleaned.dataframe)
    start = time.perf_counter()
    ReportService().build_report(
        cleaned.dataframe,
        cleaning_result=cleaned,
        chart_result=charts,
        output_path=tmp_path / "perf_report.pdf",
    )
    elapsed = time.perf_counter() - start
    assert elapsed < SLA_PDF_SECONDS, f"PDF took {elapsed:.2f}s"


def test_performance_full_e2e(large_csv_bytes: bytes, temp_output_dir: Path, tmp_path: Path) -> None:
    upload = UploadService(
        storage=LocalStorage(temp_output_dir),
        loader=DataLoader(),
        allowed_extensions=(".csv", ".xlsx"),
        max_file_size_bytes=50 * 1024 * 1024,
        max_rows=100_000,
        max_columns=100,
    )
    start = time.perf_counter()
    uploaded = upload.upload(
        session_id=generate_session_id(),
        filename="large.csv",
        file_bytes=large_csv_bytes,
    )
    cleaned = ProcessingService().process(uploaded.dataframe)
    charts = AnalysisService().generate_charts(cleaned.dataframe, output_dir=tmp_path / "charts")
    ReportService().build_report(
        cleaned.dataframe,
        cleaning_result=cleaned,
        chart_result=charts,
        output_path=tmp_path / "report.pdf",
    )
    elapsed = time.perf_counter() - start
    assert elapsed < SLA_E2E_SECONDS, f"E2E took {elapsed:.2f}s"
