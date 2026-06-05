"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "output"


@dataclass(frozen=True)
class Settings:
    """Central application settings."""

    app_name: str = "Business Data Formatter & Report Generator"
    max_file_size_mb: int = 10
    max_rows: int = 100_000
    max_columns: int = 100
    preview_rows: int = 100
    session_ttl_hours: int = 24
    output_dir: Path = DEFAULT_OUTPUT_DIR
    allowed_extensions: tuple[str, ...] = (".csv", ".xlsx")

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024


def _load_settings() -> Settings:
    output_dir = Path(os.getenv("OUTPUT_DIR", str(DEFAULT_OUTPUT_DIR)))
    if not output_dir.is_absolute():
        output_dir = PROJECT_ROOT / output_dir

    return Settings(
        app_name=os.getenv("APP_NAME", "Business Data Formatter & Report Generator"),
        max_file_size_mb=int(os.getenv("MAX_FILE_SIZE_MB", "10")),
        max_rows=int(os.getenv("MAX_ROWS", "100000")),
        max_columns=int(os.getenv("MAX_COLUMNS", "100")),
        preview_rows=int(os.getenv("PREVIEW_ROWS", "100")),
        session_ttl_hours=int(os.getenv("SESSION_TTL_HOURS", "24")),
        output_dir=output_dir,
    )


settings = _load_settings()
