"""Unit tests for upload service."""

from __future__ import annotations

from pathlib import Path

import pytest

from business_data_formatter.utils.exceptions import (
    EmptyFileError,
    FileSizeExceededError,
    InvalidFileTypeError,
    SchemaValidationError,
)
from business_data_formatter.utils.path_helpers import generate_session_id


def test_upload_csv_success(upload_service, sample_csv_bytes) -> None:
    session_id = generate_session_id()
    result = upload_service.upload(
        session_id=session_id,
        filename="sample.csv",
        file_bytes=sample_csv_bytes,
    )

    assert result.metadata.row_count == 5
    assert result.metadata.column_count == 4
    assert Path(result.metadata.stored_path).exists()


def test_upload_rejects_invalid_extension(upload_service) -> None:
    with pytest.raises(InvalidFileTypeError):
        upload_service.upload(
            session_id=generate_session_id(),
            filename="report.pdf",
            file_bytes=b"dummy",
        )


def test_upload_rejects_empty_file(upload_service) -> None:
    with pytest.raises(EmptyFileError):
        upload_service.upload(
            session_id=generate_session_id(),
            filename="empty.csv",
            file_bytes=b"",
        )


def test_upload_rejects_oversized_file(upload_service, sample_csv_bytes) -> None:
    strict_service = upload_service.__class__(
        storage=upload_service.storage,
        allowed_extensions=upload_service.allowed_extensions,
        max_file_size_bytes=10,
        max_rows=upload_service.max_rows,
        max_columns=upload_service.max_columns,
    )
    with pytest.raises(FileSizeExceededError):
        strict_service.upload(
            session_id=generate_session_id(),
            filename="sample.csv",
            file_bytes=sample_csv_bytes,
        )


def test_upload_xlsx_success(upload_service, sample_xlsx_bytes) -> None:
    result = upload_service.upload(
        session_id=generate_session_id(),
        filename="sample.xlsx",
        file_bytes=sample_xlsx_bytes,
    )
    assert result.metadata.file_type.value == "xlsx"
    assert result.metadata.row_count == 5


def test_validate_upload_without_persist(upload_service, sample_csv_bytes) -> None:
    result = upload_service.validate_upload(
        filename="sample.csv",
        file_bytes=sample_csv_bytes,
    )
    assert result.is_valid


def test_upload_rejects_too_many_columns(upload_service, sample_csv_bytes) -> None:
    strict_service = upload_service.__class__(
        storage=upload_service.storage,
        allowed_extensions=upload_service.allowed_extensions,
        max_file_size_bytes=upload_service.max_file_size_bytes,
        max_rows=upload_service.max_rows,
        max_columns=2,
    )
    with pytest.raises(SchemaValidationError):
        strict_service.upload(
            session_id=generate_session_id(),
            filename="sample.csv",
            file_bytes=sample_csv_bytes,
        )
