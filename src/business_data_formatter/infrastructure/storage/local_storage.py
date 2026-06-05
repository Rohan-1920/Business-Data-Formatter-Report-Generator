"""Secure local filesystem storage for uploaded files."""

from __future__ import annotations

from pathlib import Path

from business_data_formatter.models.enums import FileType
from business_data_formatter.utils.exceptions import StorageError
from business_data_formatter.utils.path_helpers import (
    get_uploads_dir,
    resolve_safe_path,
    sanitize_filename,
    validate_session_id,
)


class LocalStorage:
    """Persist uploaded files inside an isolated session directory."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir.resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_upload(
        self,
        *,
        session_id: str,
        filename: str,
        file_bytes: bytes,
        file_type: FileType,
    ) -> Path:
        """Securely store uploaded bytes for a session."""
        validate_session_id(session_id)
        if not file_bytes:
            raise StorageError("Cannot store an empty upload.")

        uploads_dir = get_uploads_dir(self.output_dir, session_id)
        safe_name = sanitize_filename(filename)
        extension = file_type.value
        if not safe_name.lower().endswith(f".{extension}"):
            safe_name = f"{Path(safe_name).stem}.{extension}"

        destination = resolve_safe_path(uploads_dir, safe_name)
        if destination.exists():
            destination.unlink()

        try:
            destination.write_bytes(file_bytes)
        except OSError as exc:
            raise StorageError(
                "Failed to write uploaded file to secure storage.",
                details={"path": str(destination), "reason": str(exc)},
            ) from exc

        return destination

    def read_upload(self, stored_path: str | Path) -> bytes:
        """Read a previously stored upload."""
        path = Path(stored_path).resolve()
        if not path.exists() or not path.is_file():
            raise StorageError("Stored upload file not found.", details={"path": str(path)})

        try:
            return path.read_bytes()
        except OSError as exc:
            raise StorageError(
                "Failed to read stored upload.",
                details={"path": str(path), "reason": str(exc)},
            ) from exc

    def delete_upload(self, stored_path: str | Path) -> None:
        """Delete a stored upload if it exists."""
        path = Path(stored_path)
        if path.exists() and path.is_file():
            path.unlink()
