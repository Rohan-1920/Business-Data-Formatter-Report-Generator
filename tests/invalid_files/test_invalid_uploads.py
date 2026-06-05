"""Invalid file upload tests — security and validation matrix."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from business_data_formatter.utils.exceptions import (
    EmptyFileError,
    FileLoadError,
    FileSizeExceededError,
    InvalidFileTypeError,
    SchemaValidationError,
)
from business_data_formatter.utils.file_helpers import validate_file_signature, validate_file_extension
from business_data_formatter.models.enums import FileType
from business_data_formatter.utils.path_helpers import generate_session_id

pytestmark = [pytest.mark.invalid]


class TestInvalidExtensions:
    def test_rejects_pdf_extension(self, upload_service) -> None:
        with pytest.raises(InvalidFileTypeError):
            upload_service.upload(
                session_id=generate_session_id(),
                filename="report.pdf",
                file_bytes=b"%PDF-1.4 fake",
            )

    def test_rejects_xls_extension(self, upload_service) -> None:
        with pytest.raises(InvalidFileTypeError):
            upload_service.upload(
                session_id=generate_session_id(),
                filename="legacy.xls",
                file_bytes=b"\xd0\xcf\x11\xe0",
            )

    def test_rejects_no_extension(self, upload_service) -> None:
        result = upload_service.validate_upload(filename="noextension", file_bytes=b"a,b\n1,2")
        assert not result.is_valid


class TestEmptyAndCorruptFiles:
    def test_rejects_zero_byte_file(self, upload_service) -> None:
        with pytest.raises(EmptyFileError):
            upload_service.upload(
                session_id=generate_session_id(),
                filename="empty.csv",
                file_bytes=b"",
            )

    def test_rejects_headers_only_csv(self, upload_service, fixtures_dir: Path) -> None:
        file_bytes = (fixtures_dir / "headers_only.csv").read_bytes()
        with pytest.raises((EmptyFileError, SchemaValidationError)):
            upload_service.upload(
                session_id=generate_session_id(),
                filename="headers_only.csv",
                file_bytes=file_bytes,
            )

    def test_rejects_fake_xlsx_signature(self, upload_service) -> None:
        with pytest.raises((InvalidFileTypeError, FileLoadError)):
            upload_service.upload(
                session_id=generate_session_id(),
                filename="fake.xlsx",
                file_bytes=b"NOT_A_ZIP_FILE_CONTENT",
            )

    def test_validate_signature_fake_xlsx(self) -> None:
        result = validate_file_signature(b"corrupt", FileType.XLSX)
        assert not result.is_valid

    def test_rejects_csv_with_null_bytes(self, upload_service) -> None:
        with pytest.raises((InvalidFileTypeError, FileLoadError)):
            upload_service.upload(
                session_id=generate_session_id(),
                filename="binary.csv",
                file_bytes=b"name\x00,amount\n1,2",
            )


class TestOversizedAndSchemaLimits:
    def test_rejects_file_exceeding_size_limit(self, upload_service, sample_csv_bytes: bytes) -> None:
        strict = upload_service.__class__(
            storage=upload_service.storage,
            allowed_extensions=upload_service.allowed_extensions,
            max_file_size_bytes=50,
            max_rows=upload_service.max_rows,
            max_columns=upload_service.max_columns,
        )
        with pytest.raises(FileSizeExceededError):
            strict.upload(
                session_id=generate_session_id(),
                filename="sample.csv",
                file_bytes=sample_csv_bytes,
            )

    def test_rejects_too_many_rows(self, upload_service, tmp_path: Path) -> None:
        large_path = tmp_path / "large.csv"
        pd.DataFrame({"a": range(150)}).to_csv(large_path, index=False)
        file_bytes = large_path.read_bytes()

        strict = upload_service.__class__(
            storage=upload_service.storage,
            allowed_extensions=upload_service.allowed_extensions,
            max_file_size_bytes=upload_service.max_file_size_bytes,
            max_rows=100,
            max_columns=upload_service.max_columns,
        )
        with pytest.raises(SchemaValidationError):
            strict.upload(
                session_id=generate_session_id(),
                filename="large.csv",
                file_bytes=file_bytes,
            )


class TestSecurityValidation:
    def test_path_traversal_filename_stored_safely(
        self, upload_service, sample_csv_bytes: bytes, temp_output_dir: Path
    ) -> None:
        result = upload_service.upload(
            session_id=generate_session_id(),
            filename="../../etc/passwd.csv",
            file_bytes=sample_csv_bytes,
        )
        stored = Path(result.metadata.stored_path)
        assert stored.exists()
        assert ".." not in stored.name
        assert temp_output_dir.resolve() in stored.resolve().parents

    def test_invalid_session_id_storage_blocked(self, local_storage) -> None:
        from business_data_formatter.utils.exceptions import StorageError

        with pytest.raises(StorageError):
            local_storage.save_upload(
                session_id="../bad",
                filename="test.csv",
                file_bytes=b"a\n1",
                file_type=FileType.CSV,
            )
