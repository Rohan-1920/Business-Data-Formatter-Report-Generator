"""DataFrame helper utilities."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.models.upload_metadata import ValidationResult


def validate_dataframe_schema(
    dataframe: pd.DataFrame,
    *,
    max_rows: int,
    max_columns: int,
) -> ValidationResult:
    """Validate parsed dataframe shape constraints."""
    if dataframe.empty:
        return ValidationResult.fail(
            "ERR_EMPTY_FILE",
            "File khali hai ya koi data row nahi mili.",
            row_count=0,
            column_count=len(dataframe.columns),
        )

    if len(dataframe.columns) == 0:
        return ValidationResult.fail(
            "ERR_SCHEMA",
            "File mein koi column nahi mila.",
            row_count=len(dataframe),
            column_count=0,
        )

    if len(dataframe.columns) > max_columns:
        return ValidationResult.fail(
            "ERR_SCHEMA",
            f"File mein {len(dataframe.columns)} columns hain. Limit: {max_columns}.",
            row_count=len(dataframe),
            column_count=len(dataframe.columns),
            max_columns=max_columns,
        )

    if len(dataframe) > max_rows:
        return ValidationResult.fail(
            "ERR_TOO_MANY_ROWS",
            f"File mein {len(dataframe)} rows hain. Limit: {max_rows}.",
            row_count=len(dataframe),
            max_rows=max_rows,
        )

    return ValidationResult.ok()


def preview_dataframe(dataframe: pd.DataFrame, max_rows: int) -> pd.DataFrame:
    """Return a safe preview subset for UI display."""
    return dataframe.head(max_rows).copy()


def prepare_streamlit_preview(dataframe: pd.DataFrame, max_rows: int) -> pd.DataFrame:
    """
    Prepare a preview safe for Streamlit/Arrow rendering.

    Mixed types in object columns (common in Excel exports) are cast to string
    so columns with emojis or text headers do not break st.dataframe.
    """
    preview = preview_dataframe(dataframe, max_rows)
    for column in preview.columns:
        if preview[column].dtype == object:
            preview[column] = preview[column].map(
                lambda value: "" if pd.isna(value) else str(value)
            )
    return preview


def summarize_column_types(dataframe: pd.DataFrame) -> dict[str, str]:
    """Return a mapping of column name to pandas dtype string."""
    return {column: str(dtype) for column, dtype in dataframe.dtypes.items()}
