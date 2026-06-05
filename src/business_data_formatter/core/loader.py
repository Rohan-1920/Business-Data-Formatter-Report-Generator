"""Domain-level data loading."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from business_data_formatter.infrastructure.file_reader import FileReader
from business_data_formatter.models.enums import FileType
from business_data_formatter.utils.exceptions import FileLoadError, InvalidFileTypeError


class DataLoader:
    """Load supported business files into pandas DataFrames."""

    def __init__(self, file_reader: FileReader | None = None) -> None:
        self.file_reader = file_reader or FileReader()

    def load_bytes(self, file_bytes: bytes, file_type: FileType) -> pd.DataFrame:
        """Load file bytes for a known file type."""
        if file_type == FileType.UNKNOWN:
            raise InvalidFileTypeError(
                "Unsupported file type.",
                details={"file_type": file_type.value},
            )
        return self.file_reader.read_bytes(file_bytes, file_type)

    def load_path(self, file_path: Path, file_type: FileType) -> pd.DataFrame:
        """Load a stored file from disk."""
        if file_type == FileType.UNKNOWN:
            raise InvalidFileTypeError(
                "Unsupported file type.",
                details={"file_type": file_type.value},
            )
        if not file_path.exists():
            raise FileLoadError(
                "Uploaded file path does not exist.",
                details={"path": str(file_path)},
            )
        return self.file_reader.read_path(file_path, file_type)
