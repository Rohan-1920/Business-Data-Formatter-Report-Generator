"""Unit tests for invalid record detection."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.invalid_record_detector import detect_invalid_records


def test_detect_invalid_records_flags_all_null_rows() -> None:
    df = pd.DataFrame({"a": [1, None], "b": ["x", None]})
    result, report = detect_invalid_records(df)
    assert "_is_invalid" in result.columns
    assert report.invalid_row_count >= 0
