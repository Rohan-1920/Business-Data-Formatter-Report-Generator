"""Invalid and suspicious record detection."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.models.cleaning_models import InvalidRecordReport


def detect_invalid_records(
    dataframe: pd.DataFrame,
    *,
    date_warnings: list[str] | None = None,
    flagged_column: str = "_is_invalid",
) -> tuple[pd.DataFrame, InvalidRecordReport]:
    """
    Flag invalid rows and return a structured report.

    Invalid criteria:
      - Row is entirely null
      - Numeric column contains inf values
      - Previously unparseable dates (from warnings metadata)
    """
    if dataframe.empty:
        return dataframe.copy(), InvalidRecordReport()

    result = dataframe.copy()
    invalid_mask = pd.Series(False, index=result.index)
    issues_by_column: dict[str, int] = {}
    details: list[str] = list(date_warnings or [])

    all_null_mask = result.isna().all(axis=1)
    invalid_mask |= all_null_mask
    if int(all_null_mask.sum()) > 0:
        issues_by_column["_all_null"] = int(all_null_mask.sum())

    numeric_columns = result.select_dtypes(include=["number"]).columns
    for column in numeric_columns:
        numeric_series = pd.to_numeric(result[column], errors="coerce")
        inf_mask = numeric_series.isin([float("inf"), float("-inf")])
        count = int(inf_mask.sum())
        if count > 0:
            invalid_mask |= inf_mask
            issues_by_column[str(column)] = count
            details.append(f"Column '{column}': {count} infinite value(s).")

    result[flagged_column] = invalid_mask.astype(int)
    indices = result.index[invalid_mask].tolist()

    report = InvalidRecordReport(
        invalid_row_count=int(invalid_mask.sum()),
        invalid_row_indices=[int(index) for index in indices],
        issues_by_column=issues_by_column,
        flagged_column=flagged_column,
        details=details,
    )
    return result, report
