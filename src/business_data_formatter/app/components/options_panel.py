"""Processing options sidebar panel."""

from __future__ import annotations

import streamlit as st

from business_data_formatter.models.enums import MissingStrategy
from business_data_formatter.services.workflow_service import ProcessingOptions


def render_options_panel() -> ProcessingOptions:
    """Render processing options and return selected configuration."""
    st.subheader("Processing Options")

    report_title = st.text_input(
        "Report title",
        value=st.session_state.get("report_title", "Data Processing Report"),
        help="PDF report cover par ye title aayega.",
    )
    st.session_state["report_title"] = report_title

    remove_duplicates = st.checkbox("Remove duplicate rows", value=True)
    standardize_dates = st.checkbox("Standardize dates", value=True)

    missing_label = st.selectbox(
        "Missing values",
        options=["Auto (recommended)", "Drop rows with missing", "Fill only"],
        index=0,
    )
    strategy_map = {
        "Auto (recommended)": MissingStrategy.AUTO,
        "Drop rows with missing": MissingStrategy.DROP_ROWS,
        "Fill only": MissingStrategy.FILL,
    }

    return ProcessingOptions(
        remove_duplicates=remove_duplicates,
        standardize_dates=standardize_dates,
        missing_strategy=strategy_map[missing_label],
        report_title=report_title,
    )
