"""Data preview component."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from business_data_formatter.models.upload_metadata import UploadMetadata
from business_data_formatter.utils.dataframe_helpers import (
    prepare_streamlit_preview,
    summarize_column_types,
)


def render_upload_summary(metadata: UploadMetadata) -> None:
    """Render upload metadata summary cards."""
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Filename", metadata.safe_filename)
    col2.metric("Rows", metadata.row_count)
    col3.metric("Columns", metadata.column_count)
    col4.metric("Size (KB)", round(metadata.size_bytes / 1024, 2))


def render_data_preview(
    dataframe: pd.DataFrame,
    *,
    preview_rows: int,
    title: str = "Uploaded File Preview",
) -> None:
    """Render a safe preview of uploaded data."""
    st.subheader(title)
    preview = prepare_streamlit_preview(dataframe, preview_rows)
    st.caption(f"Showing first {len(preview)} of {len(dataframe)} rows")
    st.dataframe(preview, width="stretch", hide_index=True)

    with st.expander("Column Types"):
        dtype_map = summarize_column_types(dataframe)
        dtype_df = pd.DataFrame(
            [{"Column": str(column), "Type": dtype} for column, dtype in dtype_map.items()]
        )
        st.dataframe(dtype_df, width="stretch", hide_index=True)
