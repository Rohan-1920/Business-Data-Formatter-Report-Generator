"""Unit tests for analysis service."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.services.analysis_service import AnalysisService

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_generate_charts_and_export_zip(tmp_path) -> None:
    df = pd.read_csv(FIXTURES_DIR / "sample.csv")
    service = AnalysisService()
    result = service.generate_charts(df, output_dir=tmp_path)

    assert len(result.artifacts) >= 1
    assert result.output_dir is not None
    assert all(artifact.image_bytes for artifact in result.artifacts)

    zip_bytes = service.export_charts_zip(result.artifacts)
    assert zip_bytes[:2] == b"PK"


def test_generate_charts_large_dataset_warning() -> None:
    df = pd.DataFrame({"region": ["A", "B"] * 3000, "amount": list(range(6000))})
    service = AnalysisService()
    result = service.generate_charts(df)
    assert any("Large dataset" in warning for warning in result.warnings)
