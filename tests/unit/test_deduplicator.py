"""Unit tests for deduplicator."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.deduplicator import remove_duplicate_rows


def test_remove_duplicate_rows() -> None:
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    result, removed = remove_duplicate_rows(df)
    assert removed == 1
    assert len(result) == 2
