"""Export dataframes to CSV and Excel."""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from business_data_formatter.utils.exceptions import StorageError


class FileWriter:
    """Write pandas DataFrames to common business file formats."""

    def to_csv_bytes(self, dataframe: pd.DataFrame) -> bytes:
        buffer = io.StringIO()
        dataframe.to_csv(buffer, index=False)
        return buffer.getvalue().encode("utf-8-sig")

    def to_excel_bytes(self, dataframe: pd.DataFrame) -> bytes:
        buffer = io.BytesIO()
        dataframe.to_excel(buffer, index=False, engine="openpyxl")
        buffer.seek(0)
        return buffer.read()

    def write_csv(self, dataframe: pd.DataFrame, path: Path) -> Path:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            dataframe.to_csv(path, index=False, encoding="utf-8-sig")
            return path
        except OSError as exc:
            raise StorageError(
                "CSV file write failed.",
                details={"path": str(path), "reason": str(exc)},
            ) from exc

    def write_excel(self, dataframe: pd.DataFrame, path: Path) -> Path:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            dataframe.to_excel(path, index=False, engine="openpyxl")
            return path
        except OSError as exc:
            raise StorageError(
                "Excel file write failed.",
                details={"path": str(path), "reason": str(exc)},
            ) from exc
