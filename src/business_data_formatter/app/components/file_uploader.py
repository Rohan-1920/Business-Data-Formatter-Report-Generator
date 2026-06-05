"""Reusable Streamlit upload component."""

from __future__ import annotations

import hashlib

import streamlit as st

from business_data_formatter.app.session_manager import (
    get_upload_error,
    get_upload_metadata,
    set_upload_error,
    set_upload_success,
)
from business_data_formatter.models.upload_metadata import UploadMetadata
from business_data_formatter.services.upload_service import UploadService
from business_data_formatter.utils.exceptions import BusinessDataFormatterError

UPLOAD_FINGERPRINT_KEY = "upload_fingerprint"


def _build_upload_fingerprint(filename: str, file_bytes: bytes) -> str:
    digest = hashlib.sha256(file_bytes).hexdigest()
    return f"{filename}:{len(file_bytes)}:{digest}"


def render_file_uploader(
    upload_service: UploadService,
    *,
    session_id: str,
    label: str = "Business data file upload karein",
    help_text: str = "Supported formats: CSV (.csv) aur Excel (.xlsx)",
) -> UploadMetadata | None:
    """
    Render secure file uploader and process selected file.

    Returns:
        UploadMetadata when upload succeeds, otherwise None.
    """
    uploaded_file = st.file_uploader(
        label,
        type=["csv", "xlsx"],
        help=help_text,
        key="business_data_file_uploader",
    )

    existing_error = get_upload_error()
    if existing_error:
        st.error(existing_error)

    if uploaded_file is None:
        st.session_state[UPLOAD_FINGERPRINT_KEY] = None
        return get_upload_metadata()

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name
    fingerprint = _build_upload_fingerprint(filename, file_bytes)
    existing_metadata = get_upload_metadata()

    if (
        existing_metadata is not None
        and st.session_state.get(UPLOAD_FINGERPRINT_KEY) == fingerprint
    ):
        return existing_metadata

    try:
        result = upload_service.upload(
            session_id=session_id,
            filename=filename,
            file_bytes=file_bytes,
        )
        set_upload_success(result.metadata, result.dataframe)
        st.session_state[UPLOAD_FINGERPRINT_KEY] = fingerprint
        st.success("File successfully upload aur validate ho gayi.")
        return result.metadata
    except BusinessDataFormatterError as exc:
        st.session_state[UPLOAD_FINGERPRINT_KEY] = None
        set_upload_error(exc.message)
        st.error(exc.message)
        return None
