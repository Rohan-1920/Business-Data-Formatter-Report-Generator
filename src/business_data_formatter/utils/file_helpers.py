"""File validation and format detection helpers."""

from __future__ import annotations

import csv
import io
from pathlib import Path

from business_data_formatter.models.enums import FileType
from business_data_formatter.models.upload_metadata import ValidationResult

# XLSX files are ZIP archives and start with PK signature.
XLSX_MAGIC_BYTES = b"PK\x03\x04"

CSV_ENCODINGS: tuple[str, ...] = ("utf-8-sig", "utf-8", "latin-1", "cp1252")


def get_file_extension(filename: str) -> str:
    """Return lowercase file extension including the dot."""
    return Path(filename).suffix.lower()


def is_allowed_extension(extension: str, allowed: tuple[str, ...]) -> bool:
    """Check whether extension is in the allowed list."""
    normalized = extension.lower()
    if not normalized.startswith("."):
        normalized = f".{normalized}"
    return normalized in allowed


def detect_file_type(filename: str) -> FileType:
    """Detect file type from filename extension."""
    return FileType.from_extension(get_file_extension(filename))


def validate_file_extension(filename: str, allowed: tuple[str, ...]) -> ValidationResult:
    """Validate file extension against allowed types."""
    extension = get_file_extension(filename)
    if not extension:
        return ValidationResult.fail(
            "ERR_INVALID_TYPE",
            "File extension missing. Sirf CSV (.csv) aur Excel (.xlsx) support hain.",
            extension=extension,
        )
    if not is_allowed_extension(extension, allowed):
        return ValidationResult.fail(
            "ERR_INVALID_TYPE",
            "Sirf CSV (.csv) aur Excel (.xlsx) files support hain.",
            extension=extension,
            allowed=list(allowed),
        )
    return ValidationResult.ok()


def validate_file_size(size_bytes: int, max_bytes: int) -> ValidationResult:
    """Validate uploaded file size."""
    if size_bytes <= 0:
        return ValidationResult.fail(
            "ERR_EMPTY_FILE",
            "File khali hai ya koi data nahi mili.",
            size_bytes=size_bytes,
        )
    if size_bytes > max_bytes:
        max_mb = round(max_bytes / (1024 * 1024), 2)
        actual_mb = round(size_bytes / (1024 * 1024), 2)
        return ValidationResult.fail(
            "ERR_FILE_TOO_LARGE",
            f"File {actual_mb}MB hai. Maximum allowed: {max_mb}MB.",
            size_bytes=size_bytes,
            max_bytes=max_bytes,
        )
    return ValidationResult.ok()


def validate_file_signature(file_bytes: bytes, file_type: FileType) -> ValidationResult:
    """
    Validate file content signature.

    CSV has no universal magic number, so we perform lightweight content checks.
    XLSX must begin with ZIP magic bytes.
    """
    if not file_bytes:
        return ValidationResult.fail(
            "ERR_EMPTY_FILE",
            "File khali hai ya koi data nahi mili.",
        )

    if file_type == FileType.XLSX:
        if not file_bytes.startswith(XLSX_MAGIC_BYTES):
            return ValidationResult.fail(
                "ERR_INVALID_TYPE",
                "File .xlsx lag rahi hai lekin valid Excel format nahi hai.",
            )
        return ValidationResult.ok()

    if file_type == FileType.CSV:
        sample = file_bytes[:4096]
        if b"\x00" in sample:
            return ValidationResult.fail(
                "ERR_INVALID_TYPE",
                "CSV file binary content contain karti hai. Text CSV upload karein.",
            )
        return ValidationResult.ok()

    return ValidationResult.fail(
        "ERR_INVALID_TYPE",
        "Unsupported file format.",
        file_type=file_type.value,
    )


def detect_csv_encoding(file_bytes: bytes) -> str:
    """
    Detect a usable CSV encoding from common business encodings.

    Raises UnicodeDecodeError if no supported encoding works.
    """
    for encoding in CSV_ENCODINGS:
        try:
            file_bytes.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("unknown", b"", 0, 1, "Unable to decode CSV with supported encodings.")


def sniff_csv_delimiter(sample_text: str) -> str:
    """Detect CSV delimiter from a text sample."""
    try:
        dialect = csv.Sniffer().sniff(sample_text, delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        return ","


def read_csv_sample(file_bytes: bytes, max_rows: int = 5) -> tuple[str, str]:
    """
    Decode a CSV sample and detect delimiter.

    Returns:
        Tuple of (encoding, delimiter)
    """
    encoding = detect_csv_encoding(file_bytes)
    sample_text = file_bytes[:8192].decode(encoding, errors="replace")
    delimiter = sniff_csv_delimiter(sample_text)
    _ = max_rows  # reserved for future row-based sniffing
    return encoding, delimiter
