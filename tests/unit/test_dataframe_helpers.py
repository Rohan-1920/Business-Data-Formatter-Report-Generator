"""Unit tests for dataframe validation helpers."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.utils.dataframe_helpers import validate_dataframe_schema


def test_validate_dataframe_schema_rejects_empty() -> None:
    result = validate_dataframe_schema(pd.DataFrame(), max_rows=100, max_columns=10)
    assert not result.is_valid
    assert result.error_code == "ERR_EMPTY_FILE"


def test_validate_dataframe_schema_rejects_too_many_columns() -> None:
    dataframe = pd.DataFrame({"a": [1], "b": [2], "c": [3]})
    result = validate_dataframe_schema(dataframe, max_rows=100, max_columns=2)
    assert not result.is_valid
    assert result.error_code == "ERR_SCHEMA"


def test_validate_dataframe_schema_rejects_too_many_rows() -> None:
    dataframe = pd.DataFrame({"a": list(range(5))})
    result = validate_dataframe_schema(dataframe, max_rows=3, max_columns=10)
    assert not result.is_valid
    assert result.error_code == "ERR_TOO_MANY_ROWS"


def test_validate_dataframe_schema_accepts_valid_frame() -> None:
    dataframe = pd.DataFrame({"name": ["A", "B"], "value": [1, 2]})
    result = validate_dataframe_schema(dataframe, max_rows=100, max_columns=10)
    assert result.is_valid
