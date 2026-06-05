"""Unit tests for basic cleaner functions."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.cleaner import (
    normalize_column_names,
    remove_empty_rows,
    trim_whitespace,
)


def test_normalize_column_names() -> None:
    df = pd.DataFrame({" Customer Name ": [1], "Amount ($)": [2]})
    result, renamed = normalize_column_names(df)
    assert renamed == 2
    assert list(result.columns) == ["customer_name", "amount"]


def test_trim_whitespace() -> None:
    df = pd.DataFrame({"name": ["  Acme  ", "Beta"]})
    result, trimmed = trim_whitespace(df)
    assert trimmed == 1
    assert result["name"].tolist() == ["Acme", "Beta"]


def test_remove_empty_rows() -> None:
    df = pd.DataFrame(
        {
            "name": ["A", " ", None],
            "amount": [1, None, None],
        }
    )
    result, removed = remove_empty_rows(df)
    assert removed == 2
    assert len(result) == 1
