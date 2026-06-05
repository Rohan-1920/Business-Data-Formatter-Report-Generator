"""Streamlit entry point — full upload → process → report workflow."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

import streamlit as st

from business_data_formatter.app.session_manager import (
    clear_processing_results,
    get_processing_error,
    get_processing_status,
    get_raw_dataframe,
    get_session_id,
    get_upload_metadata,
    get_workflow_result,
    init_session_state,
    reset_upload_state,
    set_processing_error,
    set_workflow_success,
)
from business_data_formatter.app.components.chart_gallery import render_chart_gallery
from business_data_formatter.app.components.data_preview import render_data_preview, render_upload_summary
from business_data_formatter.app.components.download_panel import render_download_panel
from business_data_formatter.app.components.file_uploader import render_file_uploader
from business_data_formatter.app.components.metrics_row import render_processing_metrics
from business_data_formatter.app.components.options_panel import render_options_panel
from business_data_formatter.app.components.stats_display import render_statistics
from business_data_formatter.core.loader import DataLoader
from business_data_formatter.infrastructure.storage.local_storage import LocalStorage
from business_data_formatter.services.upload_service import UploadService
from business_data_formatter.services.workflow_service import WorkflowService
from business_data_formatter.utils.dataframe_helpers import prepare_streamlit_preview
from business_data_formatter.utils.exceptions import BusinessDataFormatterError
from business_data_formatter.utils.path_helpers import cleanup_expired_sessions
from config.settings import settings


def build_upload_service() -> UploadService:
    storage = LocalStorage(settings.output_dir)
    return UploadService(
        storage=storage,
        loader=DataLoader(),
        allowed_extensions=settings.allowed_extensions,
        max_file_size_bytes=settings.max_file_size_bytes,
        max_rows=settings.max_rows,
        max_columns=settings.max_columns,
    )


def run_processing(
    workflow: WorkflowService,
    *,
    session_id: str,
    options,
) -> None:
    """Execute full pipeline with progress feedback."""
    raw_df = get_raw_dataframe()
    metadata = get_upload_metadata()
    if raw_df is None:
        st.warning("Pehle file upload karein.")
        return

    try:
        with st.spinner("Processing… cleaning, charts, aur PDF report ban raha hai."):
            result = workflow.run(
                raw_df,
                session_id=session_id,
                output_root=settings.output_dir,
                upload_metadata=metadata,
                options=options,
            )
        set_workflow_success(result)
        st.success("Processing complete! Neeche results dekhein.")
        st.rerun()
    except BusinessDataFormatterError as exc:
        set_processing_error(exc.message)
        st.error(exc.message)
    except Exception as exc:
        set_processing_error(f"Unexpected error: {exc}")
        st.error("Processing fail hui. Dobara try karein.")


def main() -> None:
    st.set_page_config(
        page_title=settings.app_name,
        page_icon="📊",
        layout="wide",
    )

    init_session_state()
    cleanup_expired_sessions(settings.output_dir, settings.session_ttl_hours)

    st.title(settings.app_name)
    st.markdown(
        "CSV ya Excel upload karein → **Process Data** → cleaned data, charts, aur PDF report download karein."
    )

    upload_service = build_upload_service()
    workflow_service = WorkflowService()
    session_id = get_session_id()

    with st.sidebar:
        st.header("Settings")
        st.write(f"Max file: **{settings.max_file_size_mb} MB**")
        st.write(f"Max rows: **{settings.max_rows:,}**")
        st.caption(f"Session: `{session_id[:8]}...`")

        if st.button("New Session / Reset", width="stretch"):
            reset_upload_state()
            st.rerun()

        st.divider()
        options = render_options_panel()

        process_disabled = get_raw_dataframe() is None
        if st.button(
            "Process Data",
            type="primary",
            disabled=process_disabled,
            width="stretch",
        ):
            clear_processing_results()
            run_processing(workflow_service, session_id=session_id, options=options)

    metadata = render_file_uploader(upload_service, session_id=session_id)
    raw_df = get_raw_dataframe()

    if metadata and raw_df is not None:
        render_upload_summary(metadata)

        workflow = get_workflow_result()
        proc_error = get_processing_error()

        if proc_error:
            st.error(proc_error)

        if workflow is not None and get_processing_status() == "done":
            if workflow.warnings:
                with st.expander("Warnings", expanded=False):
                    for warning in workflow.warnings:
                        st.warning(warning)

            render_processing_metrics(workflow.cleaning_result, workflow.chart_result)

            tab_overview, tab_raw, tab_clean, tab_stats, tab_charts, tab_download = st.tabs(
                [
                    "Overview",
                    "Raw Data",
                    "Cleaned Data",
                    "Statistics",
                    "Charts",
                    "Downloads",
                ]
            )

            with tab_overview:
                st.markdown("### Processing Summary")
                c1, c2, c3 = st.columns(3)
                c1.metric("Columns normalized", workflow.cleaning_result.columns_normalized)
                c2.metric(
                    "Date columns fixed",
                    len(workflow.cleaning_result.date_columns_standardized),
                )
                c3.metric(
                    "Invalid rows flagged",
                    workflow.cleaning_result.invalid_records.invalid_row_count,
                )
                if workflow.cleaning_result.stages:
                    stage_df = [
                        {
                            "Stage": s.name,
                            "Status": s.status,
                            "Rows in": s.rows_in,
                            "Rows out": s.rows_out,
                        }
                        for s in workflow.cleaning_result.stages
                    ]
                    st.dataframe(stage_df, width="stretch", hide_index=True)

            with tab_raw:
                render_data_preview(raw_df, preview_rows=settings.preview_rows, title="Raw Upload Preview")

            with tab_clean:
                cleaned = workflow.cleaning_result.dataframe
                st.subheader("Cleaned Data Preview")
                preview = prepare_streamlit_preview(cleaned, settings.preview_rows)
                st.caption(f"Showing first {len(preview)} of {len(cleaned)} rows")
                st.dataframe(preview, width="stretch", hide_index=True)

            with tab_stats:
                render_statistics(workflow.statistical_summary)

            with tab_charts:
                render_chart_gallery(workflow.chart_result)

            with tab_download:
                render_download_panel(workflow)

        elif get_processing_status() == "idle":
            st.info("File upload ho gayi. Sidebar se **Process Data** dabayein.")
            render_data_preview(raw_df, preview_rows=settings.preview_rows)


if __name__ == "__main__":
    main()
