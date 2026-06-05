"""Unit tests for numeric conversion."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.numeric_converter import convert_numeric_columns


def test_convert_numeric_columns() -> None:
    df = pd.DataFrame({"amount": ["1,200", "850", "430"]})
    result, converted = convert_numeric_columns(df)
    assert "amount" in converted
    assert pd.api.types.is_numeric_dtype(result["amount"])
