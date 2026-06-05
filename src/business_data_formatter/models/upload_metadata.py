"""Upload metadata models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from business_data_formatter.models.enums import FileType


@dataclass(frozen=True)
class UploadMetadata:
    """Metadata captured after a successful upload."""

    session_id: str
    filename: str
    safe_filename: str
    file_type: FileType
    size_bytes: int
    row_count: int
    column_count: int
    columns: tuple[str, ...]
    stored_path: str
    uploaded_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "filename": self.filename,
            "safe_filename": self.safe_filename,
            "file_type": self.file_type.value,
            "size_bytes": self.size_bytes,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "columns": list(self.columns),
            "stored_path": self.stored_path,
            "uploaded_at": self.uploaded_at.isoformat(),
        }


@dataclass(frozen=True)
class ValidationResult:
    """Result of file validation before processing."""

    is_valid: bool
    error_code: str | None = None
    message: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def ok(cls) -> ValidationResult:
        return cls(is_valid=True)

    @classmethod
    def fail(
        cls,
        error_code: str,
        message: str,
        **details: Any,
    ) -> ValidationResult:
        return cls(
            is_valid=False,
            error_code=error_code,
            message=message,
            details=details,
        )
