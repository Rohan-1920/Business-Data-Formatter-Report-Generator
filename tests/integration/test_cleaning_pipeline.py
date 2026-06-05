"""Integration tests for full cleaning pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.core.cleaning_config import CleaningConfig
from business_data_formatter.core.pipeline import DataCleaningPipeline
from business_data_formatter.models.enums import MissingStrategy
from business_data_formatter.services.processing_service import ProcessingService

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_pipeline_cleans_messy_sales() -> None:
    raw = pd.read_csv(FIXTURES_DIR / "messy_sales.csv")
    pipeline = DataCleaningPipeline()
    result = pipeline.run(raw)

    assert result.cleaned_row_count < result.original_row_count
    assert result.duplicates_removed >= 1 or result.empty_rows_removed >= 1
    assert result.empty_rows_removed >= 1
    assert result.columns_normalized >= 1
    assert "order_date" in result.date_columns_standardized or "order date" in str(
        result.date_columns_standardized
    ).lower()
    assert len(result.stages) >= 5
    assert result.duration_ms >= 0


def test_processing_service_with_custom_config() -> None:
    raw = pd.read_csv(FIXTURES_DIR / "sample.csv")
    config = CleaningConfig(
        missing_strategy=MissingStrategy.AUTO,
        remove_duplicates=True,
    )
    service = ProcessingService(config=config)
    result = service.process(raw)

    assert result.duplicates_removed == 1
    assert result.cleaned_row_count == 4
    assert "amount" in result.numeric_columns_converted or pd.api.types.is_numeric_dtype(
        result.dataframe["amount"]
    )


def test_pipeline_raises_on_empty_dataframe() -> None:
    pipeline = DataCleaningPipeline()
    try:
        pipeline.run(pd.DataFrame())
        raised = False
    except Exception:
        raised = True
    assert raised
