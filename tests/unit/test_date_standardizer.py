"""Unit tests for date standardization."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.date_standardizer import standardize_date_columns
from business_data_formatter.utils.date_helpers import detect_date_columns


def test_detect_date_columns() -> None:
    df = pd.DataFrame(
        {
            "order_date": ["2024-01-05", "05/02/2024"],
            "region": ["North", "South"],
        }
    )
    columns = detect_date_columns(df)
    assert "order_date" in columns


def test_standardize_date_columns() -> None:
    df = pd.DataFrame({"order_date": ["2024-01-05", "05/02/2024"]})
    result, standardized, warnings = standardize_date_columns(
        df,
        columns=["order_date"],
        auto_detect=False,
    )
    assert "order_date" in standardized
    assert result["order_date"].iloc[0] == "2024-01-05"
