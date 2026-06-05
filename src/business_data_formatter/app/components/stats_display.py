"""Statistical summary display."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from business_data_formatter.models.report_models import StatisticalSummary


def render_statistics(summary: StatisticalSummary) -> None:
    """Render statistical analysis tables."""
    st.subheader("Statistical Analysis")

    if summary.numeric_stats:
        st.markdown("**Numeric columns**")
        numeric_df = pd.DataFrame(summary.numeric_stats).T
        st.dataframe(numeric_df, width="stretch")

    missing = {k: v for k, v in summary.missing_summary.items() if v > 0}
    if missing:
        st.markdown("**Missing values (% per column)**")
        missing_df = pd.DataFrame(
            [{"Column": col, "Missing %": pct} for col, pct in sorted(missing.items(), key=lambda x: -x[1])]
        )
        st.dataframe(missing_df, width="stretch", hide_index=True)

    if summary.categorical_stats:
        st.markdown("**Categorical highlights**")
        for column, values in list(summary.categorical_stats.items())[:5]:
            top = values.get("top_values", {})
            top_text = ", ".join(f"{k} ({v})" for k, v in list(top.items())[:5])
            st.write(f"**{column}** — unique: {values.get('unique', 0)} | Top: {top_text or '—'}")

    if summary.correlation_matrix is not None and not summary.correlation_matrix.empty:
        st.markdown("**Correlation matrix**")
        st.dataframe(summary.correlation_matrix, width="stretch")
