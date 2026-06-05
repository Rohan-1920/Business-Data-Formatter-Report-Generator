"""Upload orchestration service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from business_data_formatter.core.loader import DataLoader
from business_data_formatter.infrastructure.storage.local_storage import LocalStorage
from business_data_formatter.models.enums import FileType
from business_data_formatter.models.upload_metadata import UploadMetadata, ValidationResult
from business_data_formatter.utils.dataframe_helpers import validate_dataframe_schema
from business_data_formatter.utils.exceptions import (
    BusinessDataFormatterError,
    EmptyFileError,
    FileLoadError,
    FileSizeExceededError,
    InvalidFileTypeError,
    SchemaValidationError,
    ValidationError,
)
from business_data_formatter.utils.file_helpers import (
    detect_file_type,
    validate_file_extension,
    validate_file_signature,
    validate_file_size,
)
from business_data_formatter.utils.path_helpers import sanitize_filename


@dataclass(frozen=True)
class UploadResult:
    """Successful upload result including parsed dataframe."""

    metadata: UploadMetadata
    dataframe: pd.DataFrame


class UploadService:
    """Validate, securely store, and load uploaded business files."""

    def __init__(
        self,
        *,
        storage: LocalStorage,
        loader: DataLoader | None = None,
        allowed_extensions: tuple[str, ...],
        max_file_size_bytes: int,
        max_rows: int,
        max_columns: int,
    ) -> None:
        self.storage = storage
        self.loader = loader or DataLoader()
        self.allowed_extensions = allowed_extensions
        self.max_file_size_bytes = max_file_size_bytes
        self.max_rows = max_rows
        self.max_columns = max_columns

    def validate_upload(
        self,
        *,
        filename: str,
        file_bytes: bytes,
    ) -> ValidationResult:
        """Run pre-upload validation without persisting the file."""
        checks = [
            validate_file_extension(filename, self.allowed_extensions),
            validate_file_size(len(file_bytes), self.max_file_size_bytes),
        ]

        for result in checks:
            if not result.is_valid:
                return result

        file_type = detect_file_type(filename)
        if file_type == FileType.UNKNOWN:
            return ValidationResult.fail(
                InvalidFileTypeError.error_code,
                "Sirf CSV (.csv) aur Excel (.xlsx) files support hain.",
            )

        signature_result = validate_file_signature(file_bytes, file_type)
        if not signature_result.is_valid:
            return signature_result

        return ValidationResult.ok()

    def upload(
        self,
        *,
        session_id: str,
        filename: str,
        file_bytes: bytes,
    ) -> UploadResult:
        """
        Validate, store, and parse an uploaded file.

        Raises:
            ValidationError: For invalid file type, size, or schema.
            FileLoadError: When parsing fails.
            StorageError: When secure storage fails.
        """
        validation = self.validate_upload(filename=filename, file_bytes=file_bytes)
        if not validation.is_valid:
            raise self._validation_error_from_result(validation)

        file_type = detect_file_type(filename)
        safe_filename = sanitize_filename(filename)

        stored_path = self.storage.save_upload(
            session_id=session_id,
            filename=safe_filename,
            file_bytes=file_bytes,
            file_type=file_type,
        )

        try:
            dataframe = self.loader.load_path(stored_path, file_type)
        except BusinessDataFormatterError:
            self.storage.delete_upload(stored_path)
            raise
        except Exception as exc:
            self.storage.delete_upload(stored_path)
            raise FileLoadError(
                "File load karte waqt unexpected error aaya.",
                details={"reason": str(exc)},
            ) from exc

        schema_result = validate_dataframe_schema(
            dataframe,
            max_rows=self.max_rows,
            max_columns=self.max_columns,
        )
        if not schema_result.is_valid:
            self.storage.delete_upload(stored_path)
            raise self._validation_error_from_result(schema_result)

        metadata = UploadMetadata(
            session_id=session_id,
            filename=filename,
            safe_filename=stored_path.name,
            file_type=file_type,
            size_bytes=len(file_bytes),
            row_count=len(dataframe),
            column_count=len(dataframe.columns),
            columns=tuple(str(column) for column in dataframe.columns),
            stored_path=str(stored_path),
        )
        return UploadResult(metadata=metadata, dataframe=dataframe)

    @staticmethod
    def _validation_error_from_result(result: ValidationResult) -> ValidationError:
        mapping: dict[str, type[ValidationError]] = {
            "ERR_INVALID_TYPE": InvalidFileTypeError,
            "ERR_FILE_TOO_LARGE": FileSizeExceededError,
            "ERR_EMPTY_FILE": EmptyFileError,
            "ERR_SCHEMA": SchemaValidationError,
            "ERR_TOO_MANY_ROWS": SchemaValidationError,
        }
        error_cls = mapping.get(result.error_code or "", ValidationError)
        return error_cls(result.message or "Validation failed.", details=result.details)
