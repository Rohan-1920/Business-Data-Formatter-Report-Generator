"""Unit tests for missing value handling."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.missing_value_handler import handle_missing_values
from business_data_formatter.models.enums import MissingStrategy


def test_handle_missing_values_auto_fill() -> None:
    df = pd.DataFrame(
        {
            "amount": [100.0, None, 300.0],
            "region": ["North", None, "East"],
        }
    )
    result, summary = handle_missing_values(df, strategy=MissingStrategy.AUTO)
    assert summary["missing_after"] == 0
    assert "amount_was_missing" in result.columns
    assert result["region"].isna().sum() == 0


def test_handle_missing_values_drop_rows() -> None:
    df = pd.DataFrame({"amount": [1.0, None], "region": ["A", "B"]})
    result, summary = handle_missing_values(df, strategy=MissingStrategy.DROP_ROWS)
    assert len(result) == 1
    assert summary["actions"][0]["action"] == "drop_rows"
