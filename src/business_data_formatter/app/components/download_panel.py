"""Download buttons for all generated outputs."""

from __future__ import annotations

import streamlit as st

from business_data_formatter.services.workflow_service import WorkflowResult


def render_download_panel(result: WorkflowResult) -> None:
    """Render download buttons for exports."""
    st.subheader("Downloads")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="Download Cleaned CSV",
            data=result.cleaned_csv_bytes,
            file_name="cleaned_data.csv",
            mime="text/csv",
            width="stretch",
        )
        st.download_button(
            label="Download PDF Report",
            data=result.report_artifact.pdf_bytes,
            file_name="data_report.pdf",
            mime="application/pdf",
            width="stretch",
        )

    with col2:
        st.download_button(
            label="Download Cleaned Excel",
            data=result.cleaned_excel_bytes,
            file_name="cleaned_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )
        if result.charts_zip_bytes:
            st.download_button(
                label="Download Charts (ZIP)",
                data=result.charts_zip_bytes,
                file_name="charts.zip",
                mime="application/zip",
                width="stretch",
            )

    st.download_button(
        label="Download Full Bundle (ZIP) — CSV, Excel, Charts, PDF, Summary",
        data=result.full_bundle_bytes,
        file_name="business_data_full_bundle.zip",
        mime="application/zip",
        width="stretch",
    )

    st.caption(f"Files saved locally: `{result.session_output_dir}`")
