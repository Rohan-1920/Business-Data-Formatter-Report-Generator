"""Duplicate row detection and removal."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.models.enums import DuplicateKeepStrategy


def remove_duplicate_rows(
    dataframe: pd.DataFrame,
    *,
    keep: DuplicateKeepStrategy = DuplicateKeepStrategy.FIRST,
    subset: list[str] | None = None,
) -> tuple[pd.DataFrame, int]:
    """
    Remove duplicate rows from a dataframe.

    Returns:
        Tuple of (deduplicated dataframe, duplicates_removed count)
    """
    if dataframe.empty:
        return dataframe.copy(), 0

    before = len(dataframe)
    deduped = dataframe.drop_duplicates(keep=keep.value, subset=subset)
    removed = before - len(deduped)
    return deduped.reset_index(drop=True), removed
