"""Data cleaning pipeline orchestration."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

import pandas as pd

from business_data_formatter.core.cleaner import (
    normalize_column_names,
    remove_empty_rows,
    trim_whitespace,
)
from business_data_formatter.core.cleaning_config import CleaningConfig
from business_data_formatter.core.cleaning_logger import CleaningLogger
from business_data_formatter.core.date_standardizer import standardize_date_columns
from business_data_formatter.core.deduplicator import remove_duplicate_rows
from business_data_formatter.core.invalid_record_detector import detect_invalid_records
from business_data_formatter.core.missing_value_handler import handle_missing_values
from business_data_formatter.core.numeric_converter import convert_numeric_columns
from business_data_formatter.models.cleaning_models import CleaningResult, InvalidRecordReport
from business_data_formatter.utils.date_helpers import detect_date_columns
from business_data_formatter.utils.exceptions import CleaningError

StageFunc = Callable[[pd.DataFrame], tuple[pd.DataFrame, Any]]


class DataCleaningPipeline:
    """Run reusable cleaning stages on a pandas DataFrame."""

    def __init__(self, config: CleaningConfig | None = None) -> None:
        self.config = config or CleaningConfig.from_yaml()

    def run(self, dataframe: pd.DataFrame) -> CleaningResult:
        """Execute all configured cleaning stages."""
        if dataframe is None:
            raise CleaningError("Input dataframe is None.")
        if dataframe.empty:
            raise CleaningError("Input dataframe is empty — cleaning pipeline cannot run.")

        start = time.perf_counter()
        cleaning_logger = CleaningLogger()
        original_row_count = len(dataframe)
        working = dataframe.copy()

        duplicates_removed = 0
        empty_rows_removed = 0
        columns_normalized = 0
        cells_trimmed = 0
        numeric_columns_converted: list[str] = []
        date_columns_standardized: list[str] = []
        missing_values_handled: dict[str, Any] = {}
        invalid_records = InvalidRecordReport()
        date_warnings: list[str] = []

        try:
            working, columns_normalized = self._run_stage(
                cleaning_logger,
                "normalize_column_names",
                working,
                enabled=self.config.normalize_column_names,
                func=normalize_column_names,
            )
            working, cells_trimmed = self._run_stage(
                cleaning_logger,
                "trim_whitespace",
                working,
                enabled=self.config.trim_whitespace,
                func=trim_whitespace,
            )
            working, empty_rows_removed = self._run_stage(
                cleaning_logger,
                "remove_empty_rows",
                working,
                enabled=self.config.remove_empty_rows,
                func=remove_empty_rows,
            )

            if self.config.convert_numeric:
                rows_in = len(working)
                cleaning_logger.start_stage("convert_numeric", rows_in=rows_in)
                working, numeric_columns_converted = convert_numeric_columns(working)
                cleaning_logger.end_stage(
                    rows_out=len(working),
                    rows_in=rows_in,
                    converted_columns=numeric_columns_converted,
                )

            date_columns = self._resolve_date_columns(working)
            if date_columns:
                rows_in = len(working)
                cleaning_logger.start_stage("standardize_dates", rows_in=rows_in)
                working, date_columns_standardized, warnings = standardize_date_columns(
                    working,
                    columns=date_columns,
                    auto_detect=False,
                    target_format=self.config.date_target_format,
                )
                date_warnings.extend(warnings)
                for warning in warnings:
                    cleaning_logger.warn(warning)
                cleaning_logger.end_stage(
                    rows_out=len(working),
                    rows_in=rows_in,
                    standardized_columns=date_columns_standardized,
                )

            rows_in = len(working)
            cleaning_logger.start_stage("handle_missing_values", rows_in=rows_in)
            working, missing_values_handled = handle_missing_values(
                working,
                strategy=self.config.missing_strategy,
                numeric_fill=self.config.numeric_fill,
                categorical_fill=self.config.categorical_fill,
                max_missing_ratio_for_drop_column=self.config.max_missing_ratio_for_drop_column,
            )
            cleaning_logger.end_stage(
                rows_out=len(working),
                rows_in=rows_in,
                **missing_values_handled,
            )

            if self.config.remove_duplicates:
                rows_in = len(working)
                cleaning_logger.start_stage("remove_duplicates", rows_in=rows_in)
                working, duplicates_removed = remove_duplicate_rows(
                    working,
                    keep=self.config.duplicate_keep,
                )
                cleaning_logger.end_stage(
                    rows_out=len(working),
                    rows_in=rows_in,
                    duplicates_removed=duplicates_removed,
                )

            if self.config.detect_invalid_records:
                rows_in = len(working)
                cleaning_logger.start_stage("detect_invalid_records", rows_in=rows_in)
                working, invalid_records = detect_invalid_records(
                    working,
                    date_warnings=date_warnings,
                )
                if invalid_records.invalid_row_count > 0:
                    cleaning_logger.warn(
                        f"{invalid_records.invalid_row_count} invalid record(s) flagged."
                    )
                cleaning_logger.end_stage(
                    rows_out=len(working),
                    rows_in=rows_in,
                    invalid_row_count=invalid_records.invalid_row_count,
                )

            if working.empty:
                raise CleaningError(
                    "Cleaning ke baad koi row nahi bachi. Upload file check karein."
                )

        except CleaningError:
            raise
        except Exception as exc:
            raise CleaningError(
                "Data cleaning pipeline unexpected error par fail hui.",
                details={"reason": str(exc)},
            ) from exc

        duration_ms = (time.perf_counter() - start) * 1000
        return CleaningResult(
            dataframe=working,
            original_row_count=original_row_count,
            cleaned_row_count=len(working),
            duplicates_removed=duplicates_removed,
            empty_rows_removed=empty_rows_removed,
            columns_normalized=columns_normalized,
            cells_trimmed=cells_trimmed,
            numeric_columns_converted=numeric_columns_converted,
            date_columns_standardized=date_columns_standardized,
            missing_values_handled=missing_values_handled,
            invalid_records=invalid_records,
            stages=cleaning_logger.stages,
            warnings=cleaning_logger.warnings,
            duration_ms=round(duration_ms, 2),
        )

    def _resolve_date_columns(self, dataframe: pd.DataFrame) -> list[str]:
        if self.config.date_columns == "auto":
            return detect_date_columns(dataframe)
        if isinstance(self.config.date_columns, list):
            return [col for col in self.config.date_columns if col in dataframe.columns]
        return []

    @staticmethod
    def _run_stage(
        logger: CleaningLogger,
        stage_name: str,
        dataframe: pd.DataFrame,
        *,
        enabled: bool,
        func: StageFunc,
    ) -> tuple[pd.DataFrame, Any]:
        if not enabled:
            return dataframe, 0

        rows_in = len(dataframe)
        logger.start_stage(stage_name, rows_in=rows_in)
        result_df, metric = func(dataframe)
        logger.end_stage(rows_out=len(result_df), rows_in=rows_in, metric=metric)
        return result_df, metric
