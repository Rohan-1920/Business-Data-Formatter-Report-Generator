"""Low-level file reading utilities for CSV and Excel."""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from business_data_formatter.models.enums import FileType
from business_data_formatter.utils.exceptions import FileLoadError
from business_data_formatter.utils.file_helpers import read_csv_sample


class FileReader:
    """Read uploaded business files into pandas DataFrames."""

    def read_bytes(self, file_bytes: bytes, file_type: FileType) -> pd.DataFrame:
        """Parse in-memory file bytes."""
        if file_type == FileType.CSV:
            return self._read_csv_bytes(file_bytes)
        if file_type == FileType.XLSX:
            return self._read_xlsx_bytes(file_bytes)
        raise FileLoadError(
            "Unsupported file type.",
            details={"file_type": file_type.value},
        )

    def read_path(self, file_path: Path, file_type: FileType) -> pd.DataFrame:
        """Parse a file from disk."""
        try:
            file_bytes = file_path.read_bytes()
        except OSError as exc:
            raise FileLoadError(
                "Unable to read uploaded file from disk.",
                details={"path": str(file_path), "reason": str(exc)},
            ) from exc
        return self.read_bytes(file_bytes, file_type)

    def _read_csv_bytes(self, file_bytes: bytes) -> pd.DataFrame:
        try:
            encoding, delimiter = read_csv_sample(file_bytes)
            buffer = io.BytesIO(file_bytes)
            dataframe = pd.read_csv(
                buffer,
                encoding=encoding,
                sep=delimiter,
                engine="python",
            )
        except UnicodeDecodeError as exc:
            raise FileLoadError(
                "CSV encoding detect nahi ho saki. UTF-8 ya Latin-1 file use karein.",
                details={"reason": str(exc)},
            ) from exc
        except pd.errors.EmptyDataError as exc:
            raise FileLoadError(
                "CSV file khali hai ya sirf headers contain karti hai.",
                details={"reason": str(exc)},
            ) from exc
        except Exception as exc:
            raise FileLoadError(
                "CSV file parse nahi ho saki.",
                details={"reason": str(exc)},
            ) from exc

        return dataframe

    def _read_xlsx_bytes(self, file_bytes: bytes) -> pd.DataFrame:
        try:
            buffer = io.BytesIO(file_bytes)
            dataframe = pd.read_excel(buffer, engine="openpyxl", sheet_name=0)
        except ImportError as exc:
            raise FileLoadError(
                "Excel support unavailable. openpyxl install karein.",
                details={"reason": str(exc)},
            ) from exc
        except ValueError as exc:
            raise FileLoadError(
                "Excel file corrupt hai, password protected hai, ya empty sheet hai.",
                details={"reason": str(exc)},
            ) from exc
        except Exception as exc:
            raise FileLoadError(
                "Excel file parse nahi ho saki.",
                details={"reason": str(exc)},
            ) from exc

        return dataframe
