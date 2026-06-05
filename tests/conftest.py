"""Shared pytest fixtures and marker configuration."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from business_data_formatter.core.chart_config import ChartConfig
from business_data_formatter.core.cleaning_config import CleaningConfig
from business_data_formatter.core.loader import DataLoader
from business_data_formatter.core.pipeline import DataCleaningPipeline
from business_data_formatter.infrastructure.storage.local_storage import LocalStorage
from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService
from business_data_formatter.services.upload_service import UploadService

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


def pytest_configure(config: pytest.Config) -> None:
    """Register custom markers."""
    markers = [
        ("unit", "Unit tests — fast, isolated"),
        ("integration", "Integration tests — cross-module flows"),
        ("edge", "Edge case and boundary tests"),
        ("invalid", "Invalid file and security tests"),
        ("performance", "Performance SLA tests (may be slow)"),
        ("uat", "User acceptance scenarios"),
        ("slow", "Slow tests excluded from fast CI runs"),
    ]
    for name, description in markers:
        config.addinivalue_line("markers", f"{name}: {description}")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Auto-apply markers based on test path."""
    for item in items:
        path = str(item.fspath)
        if "/unit/" in path or "\\unit\\" in path:
            item.add_marker(pytest.mark.unit)
        elif "/integration/" in path or "\\integration\\" in path:
            item.add_marker(pytest.mark.integration)
        elif "/edge_cases/" in path or "\\edge_cases\\" in path:
            item.add_marker(pytest.mark.edge)
        elif "/invalid_files/" in path or "\\invalid_files\\" in path:
            item.add_marker(pytest.mark.invalid)
        elif "/performance/" in path or "\\performance\\" in path:
            item.add_marker(pytest.mark.performance)
            item.add_marker(pytest.mark.slow)
        elif "/uat/" in path or "\\uat\\" in path:
            item.add_marker(pytest.mark.uat)


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


@pytest.fixture
def sample_csv_bytes(fixtures_dir: Path) -> bytes:
    return (fixtures_dir / "sample.csv").read_bytes()


@pytest.fixture
def sample_xlsx_bytes(fixtures_dir: Path, tmp_path: Path) -> bytes:
    xlsx_path = tmp_path / "sample.xlsx"
    dataframe = pd.read_csv(fixtures_dir / "sample.csv")
    dataframe.to_excel(xlsx_path, index=False, engine="openpyxl")
    return xlsx_path.read_bytes()


@pytest.fixture
def temp_output_dir(tmp_path: Path) -> Path:
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    return output_dir


@pytest.fixture
def local_storage(temp_output_dir: Path) -> LocalStorage:
    return LocalStorage(temp_output_dir)


@pytest.fixture
def cleaning_pipeline() -> DataCleaningPipeline:
    return DataCleaningPipeline(CleaningConfig.from_yaml())


@pytest.fixture
def processing_service() -> ProcessingService:
    return ProcessingService(config=CleaningConfig.from_yaml())


@pytest.fixture
def analysis_service() -> AnalysisService:
    return AnalysisService(config=ChartConfig.from_yaml())


@pytest.fixture
def report_service() -> ReportService:
    return ReportService()


@pytest.fixture
def upload_service(local_storage: LocalStorage) -> UploadService:
    return UploadService(
        storage=local_storage,
        loader=DataLoader(),
        allowed_extensions=(".csv", ".xlsx"),
        max_file_size_bytes=10 * 1024 * 1024,
        max_rows=100_000,
        max_columns=100,
    )
