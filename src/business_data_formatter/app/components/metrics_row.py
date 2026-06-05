"""Processing metrics display."""

from __future__ import annotations

import streamlit as st

from business_data_formatter.models.cleaning_models import CleaningResult
from business_data_formatter.models.chart_models import ChartGenerationResult


def render_processing_metrics(
    cleaning: CleaningResult,
    charts: ChartGenerationResult,
) -> None:
    """Show high-level processing outcome metrics."""
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Original rows", f"{cleaning.original_row_count:,}")
    col2.metric("Cleaned rows", f"{cleaning.cleaned_row_count:,}")
    col3.metric("Duplicates removed", f"{cleaning.duplicates_removed:,}")
    col4.metric("Empty rows removed", f"{cleaning.empty_rows_removed:,}")
    col5.metric("Charts", len(charts.artifacts))

    if cleaning.duration_ms:
        st.caption(f"Cleaning time: {cleaning.duration_ms:.0f} ms | Charts: {charts.duration_ms:.0f} ms")
