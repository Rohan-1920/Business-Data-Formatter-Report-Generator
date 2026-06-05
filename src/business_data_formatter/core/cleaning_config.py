"""Cleaning configuration loaded from defaults or YAML."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from business_data_formatter.models.enums import DuplicateKeepStrategy, MissingStrategy

DEFAULT_RULES_PATH = Path(__file__).resolve().parents[3] / "config" / "cleaning_rules.yaml"


@dataclass(frozen=True)
class CleaningConfig:
    """Configuration for the data cleaning pipeline."""

    trim_whitespace: bool = True
    normalize_column_names: bool = True
    remove_empty_rows: bool = True
    remove_duplicates: bool = True
    duplicate_keep: DuplicateKeepStrategy = DuplicateKeepStrategy.FIRST
    missing_strategy: MissingStrategy = MissingStrategy.AUTO
    numeric_fill: str = "median"
    categorical_fill: str = "mode"
    max_missing_ratio_for_drop_column: float = 0.5
    date_target_format: str = "%Y-%m-%d"
    date_columns: str | list[str] = "auto"
    convert_numeric: bool = True
    detect_invalid_records: bool = True

    @classmethod
    def from_yaml(cls, path: Path | None = None) -> CleaningConfig:
        """Load cleaning config from YAML file."""
        rules_path = path or DEFAULT_RULES_PATH
        if not rules_path.exists():
            return cls()

        with rules_path.open("r", encoding="utf-8") as handle:
            raw: dict[str, Any] = yaml.safe_load(handle) or {}

        duplicate_keep = DuplicateKeepStrategy(raw.get("duplicate_keep", "first"))
        missing_strategy = MissingStrategy(raw.get("missing_strategy", "auto"))

        return cls(
            trim_whitespace=bool(raw.get("trim_whitespace", True)),
            normalize_column_names=bool(raw.get("normalize_column_names", True)),
            remove_empty_rows=bool(raw.get("remove_empty_rows", True)),
            remove_duplicates=bool(raw.get("remove_duplicates", True)),
            duplicate_keep=duplicate_keep,
            missing_strategy=missing_strategy,
            numeric_fill=str(raw.get("numeric_fill", "median")),
            categorical_fill=str(raw.get("categorical_fill", "mode")),
            max_missing_ratio_for_drop_column=float(
                raw.get("max_missing_ratio_for_drop_column", 0.5)
            ),
            date_target_format=str(raw.get("date_target_format", "%Y-%m-%d")),
            date_columns=raw.get("date_columns", "auto"),
            convert_numeric=bool(raw.get("convert_numeric", True)),
            detect_invalid_records=bool(raw.get("detect_invalid_records", True)),
        )
