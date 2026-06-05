"""Edge case tests for data cleaning pipeline."""

from __future__ import annotations

import pandas as pd
import pytest

from business_data_formatter.core.pipeline import DataCleaningPipeline
from business_data_formatter.models.enums import MissingStrategy
from business_data_formatter.core.cleaning_config import CleaningConfig
from business_data_formatter.utils.exceptions import CleaningError

pytestmark = [pytest.mark.edge]


def test_single_row_after_cleaning() -> None:
    df = pd.DataFrame({"name": ["Only"], "amount": [1]})
    result = DataCleaningPipeline().run(df)
    assert result.cleaned_row_count == 1


def test_all_null_column_dropped_or_handled() -> None:
    df = pd.DataFrame(
        {
            "name": ["A", "B"],
            "empty_col": [None, None],
            "amount": [10, 20],
        }
    )
    result = DataCleaningPipeline().run(df)
    assert "empty_col" not in result.dataframe.columns or result.dataframe["empty_col"].isna().all()


def test_partial_duplicate_rows_not_removed_when_notes_differ() -> None:
    """Full-row dedupe only — differing notes means rows are not duplicates."""
    df = pd.DataFrame(
        {
            "name": ["Acme", "Acme"],
            "amount": [100, 100],
            "notes": ["a", "b"],
        }
    )
    result = DataCleaningPipeline().run(df)
    assert result.duplicates_removed == 0
    assert result.cleaned_row_count == 2


def test_full_row_duplicates_removed() -> None:
    df = pd.DataFrame(
        {
            "name": ["Acme", "Acme"],
            "amount": [100, 100],
            "notes": ["a", "a"],
        }
    )
    result = DataCleaningPipeline().run(df)
    assert result.duplicates_removed == 1
    assert result.cleaned_row_count == 1


def test_drop_rows_missing_strategy() -> None:
    df = pd.DataFrame({"a": [1, None], "b": [2, 3]})
    config = CleaningConfig(missing_strategy=MissingStrategy.DROP_ROWS)
    result = DataCleaningPipeline(config).run(df)
    assert result.cleaned_row_count == 1


def test_non_numeric_amount_stays_handled() -> None:
    df = pd.DataFrame({"amount": ["10", "bad", "30"]})
    result = DataCleaningPipeline().run(df)
    assert result.cleaned_row_count == 3


def test_empty_dataframe_raises() -> None:
    with pytest.raises(CleaningError):
        DataCleaningPipeline().run(pd.DataFrame())


def test_high_cardinality_categorical_survives() -> None:
    df = pd.DataFrame(
        {
            "id": [f"id_{i}" for i in range(50)],
            "amount": list(range(50)),
        }
    )
    result = DataCleaningPipeline().run(df)
    assert result.cleaned_row_count == 50
