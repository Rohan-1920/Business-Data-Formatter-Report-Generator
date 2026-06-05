"""Integration tests for secure local upload flow."""

from __future__ import annotations

from pathlib import Path

from business_data_formatter.core.loader import DataLoader
from business_data_formatter.infrastructure.storage.local_storage import LocalStorage
from business_data_formatter.services.upload_service import UploadService
from business_data_formatter.utils.path_helpers import generate_session_id


def test_end_to_end_upload_preview_flow(temp_output_dir, sample_csv_bytes) -> None:
    session_id = generate_session_id()
    storage = LocalStorage(temp_output_dir)
    service = UploadService(
        storage=storage,
        loader=DataLoader(),
        allowed_extensions=(".csv", ".xlsx"),
        max_file_size_bytes=10 * 1024 * 1024,
        max_rows=100_000,
        max_columns=100,
    )

    result = service.upload(
        session_id=session_id,
        filename="../../sales data.csv",
        file_bytes=sample_csv_bytes,
    )

    stored_path = Path(result.metadata.stored_path)
    assert stored_path.exists()
    assert session_id in str(stored_path)
    assert "sales_data.csv" in stored_path.name
    assert result.dataframe.shape[0] == 5
    assert list(result.dataframe.columns) == ["name", "amount", "order_date", "region"]
