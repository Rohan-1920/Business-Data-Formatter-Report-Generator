"""Unit tests for file helper utilities."""

from __future__ import annotations

import pytest

from business_data_formatter.models.enums import FileType
from business_data_formatter.utils.file_helpers import (
    detect_csv_encoding,
    detect_file_type,
    validate_file_extension,
    validate_file_signature,
    validate_file_size,
)


def test_detect_file_type_csv() -> None:
    assert detect_file_type("sales.csv") == FileType.CSV


def test_detect_file_type_xlsx() -> None:
    assert detect_file_type("sales.xlsx") == FileType.XLSX


def test_validate_file_extension_rejects_pdf() -> None:
    result = validate_file_extension("report.pdf", (".csv", ".xlsx"))
    assert not result.is_valid
    assert result.error_code == "ERR_INVALID_TYPE"


def test_validate_file_size_rejects_empty() -> None:
    result = validate_file_size(0, 1024)
    assert not result.is_valid
    assert result.error_code == "ERR_EMPTY_FILE"


def test_validate_file_size_rejects_large_file() -> None:
    result = validate_file_size(2048, 1024)
    assert not result.is_valid
    assert result.error_code == "ERR_FILE_TOO_LARGE"


def test_validate_file_signature_for_xlsx(sample_xlsx_bytes: bytes) -> None:
    result = validate_file_signature(sample_xlsx_bytes, FileType.XLSX)
    assert result.is_valid


def test_validate_file_signature_rejects_fake_xlsx() -> None:
    result = validate_file_signature(b"not-a-zip-file", FileType.XLSX)
    assert not result.is_valid


def test_detect_csv_encoding(sample_csv_bytes: bytes) -> None:
    encoding = detect_csv_encoding(sample_csv_bytes)
    assert encoding in {"utf-8", "utf-8-sig", "latin-1", "cp1252"}
