"""Streamlit session state management.

Note: Avoid importing workflow_service at module level — prevents partial
module load and Streamlit hot-reload leaving stale incomplete modules.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pandas as pd
import streamlit as st

from business_data_formatter.models.upload_metadata import UploadMetadata
from business_data_formatter.utils.path_helpers import generate_session_id

if TYPE_CHECKING:
    from business_data_formatter.services.workflow_service import (
        ProcessingOptions,
        WorkflowResult,
    )

SESSION_ID_KEY = "session_id"
UPLOAD_METADATA_KEY = "upload_metadata"
RAW_DATAFRAME_KEY = "raw_dataframe"
UPLOAD_ERROR_KEY = "upload_error"
WORKFLOW_RESULT_KEY = "workflow_result"
PROCESSING_OPTIONS_KEY = "processing_options"
PROCESSING_STATUS_KEY = "processing_status"
PROCESSING_ERROR_KEY = "processing_error"
REPORT_TITLE_KEY = "report_title"

__all__ = [
    "SESSION_ID_KEY",
    "UPLOAD_METADATA_KEY",
    "RAW_DATAFRAME_KEY",
    "UPLOAD_ERROR_KEY",
    "WORKFLOW_RESULT_KEY",
    "PROCESSING_OPTIONS_KEY",
    "PROCESSING_STATUS_KEY",
    "PROCESSING_ERROR_KEY",
    "REPORT_TITLE_KEY",
    "init_session_state",
    "get_session_id",
    "set_upload_success",
    "set_upload_error",
    "get_upload_error",
    "clear_processing_results",
    "reset_upload_state",
    "set_workflow_success",
    "set_processing_error",
    "get_upload_metadata",
    "get_raw_dataframe",
    "get_workflow_result",
    "get_processing_status",
    "get_processing_error",
    "get_report_title",
    "set_report_title",
    "get_processing_options",
]


def init_session_state() -> None:
    """Initialize required Streamlit session keys."""
    defaults: dict[str, object] = {
        SESSION_ID_KEY: generate_session_id(),
        UPLOAD_METADATA_KEY: None,
        RAW_DATAFRAME_KEY: None,
        UPLOAD_ERROR_KEY: None,
        WORKFLOW_RESULT_KEY: None,
        PROCESSING_OPTIONS_KEY: None,
        PROCESSING_STATUS_KEY: "idle",
        PROCESSING_ERROR_KEY: None,
        REPORT_TITLE_KEY: "Data Processing Report",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_session_id() -> str:
    init_session_state()
    return st.session_state[SESSION_ID_KEY]


def set_upload_success(metadata: UploadMetadata, dataframe: pd.DataFrame) -> None:
    st.session_state[UPLOAD_METADATA_KEY] = metadata
    st.session_state[RAW_DATAFRAME_KEY] = dataframe
    st.session_state[UPLOAD_ERROR_KEY] = None
    clear_processing_results()


def set_upload_error(message: str) -> None:
    st.session_state[UPLOAD_ERROR_KEY] = message
    st.session_state[UPLOAD_METADATA_KEY] = None
    st.session_state[RAW_DATAFRAME_KEY] = None
    clear_processing_results()


def get_upload_error() -> str | None:
    """Return last upload error message, if any."""
    init_session_state()
    return st.session_state.get(UPLOAD_ERROR_KEY)


def clear_processing_results() -> None:
    st.session_state[WORKFLOW_RESULT_KEY] = None
    st.session_state[PROCESSING_STATUS_KEY] = "idle"
    st.session_state[PROCESSING_ERROR_KEY] = None


def reset_upload_state() -> None:
    st.session_state[SESSION_ID_KEY] = generate_session_id()
    st.session_state[UPLOAD_METADATA_KEY] = None
    st.session_state[RAW_DATAFRAME_KEY] = None
    st.session_state[UPLOAD_ERROR_KEY] = None
    st.session_state.pop("upload_fingerprint", None)
    clear_processing_results()


def set_workflow_success(result: Any) -> None:
    st.session_state[WORKFLOW_RESULT_KEY] = result
    st.session_state[PROCESSING_STATUS_KEY] = "done"
    st.session_state[PROCESSING_ERROR_KEY] = None


def set_processing_error(message: str) -> None:
    st.session_state[PROCESSING_ERROR_KEY] = message
    st.session_state[PROCESSING_STATUS_KEY] = "error"
    st.session_state[WORKFLOW_RESULT_KEY] = None


def get_upload_metadata() -> UploadMetadata | None:
    init_session_state()
    return st.session_state.get(UPLOAD_METADATA_KEY)


def get_raw_dataframe() -> pd.DataFrame | None:
    init_session_state()
    return st.session_state.get(RAW_DATAFRAME_KEY)


def get_workflow_result() -> Any:
    init_session_state()
    return st.session_state.get(WORKFLOW_RESULT_KEY)


def get_processing_status() -> str:
    init_session_state()
    return st.session_state.get(PROCESSING_STATUS_KEY, "idle")


def get_processing_error() -> str | None:
    init_session_state()
    return st.session_state.get(PROCESSING_ERROR_KEY)


def get_report_title() -> str:
    init_session_state()
    return st.session_state.get(REPORT_TITLE_KEY, "Data Processing Report")


def set_report_title(title: str) -> None:
    st.session_state[REPORT_TITLE_KEY] = title


def get_processing_options() -> Any:
    """Build processing options from session (lazy import to avoid cycles)."""
    from business_data_formatter.services.workflow_service import ProcessingOptions

    init_session_state()
    stored = st.session_state.get(PROCESSING_OPTIONS_KEY)
    if stored is not None:
        return stored
    return ProcessingOptions(report_title=get_report_title())
