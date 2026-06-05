"""Processing service for data cleaning orchestration."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from business_data_formatter.core.cleaning_config import CleaningConfig
from business_data_formatter.core.pipeline import DataCleaningPipeline
from business_data_formatter.infrastructure.logging_setup import configure_logging
from business_data_formatter.models.cleaning_models import CleaningResult
from business_data_formatter.utils.exceptions import CleaningError


class ProcessingService:
    """High-level API for running the cleaning pipeline."""

    def __init__(
        self,
        *,
        pipeline: DataCleaningPipeline | None = None,
        config: CleaningConfig | None = None,
        log_file: Path | None = None,
    ) -> None:
        configure_logging(log_file=log_file)
        self.pipeline = pipeline or DataCleaningPipeline(config=config)

    def process(
        self,
        dataframe: pd.DataFrame,
        *,
        config: CleaningConfig | None = None,
    ) -> CleaningResult:
        """Run cleaning pipeline and return structured result."""
        pipeline = DataCleaningPipeline(config) if config is not None else self.pipeline
        try:
            return pipeline.run(dataframe)
        except CleaningError:
            raise
        except Exception as exc:
            raise CleaningError(
                "Processing service failed to clean data.",
                details={"reason": str(exc)},
            ) from exc

    @staticmethod
    def save_processing_log(result: CleaningResult, log_path: Path) -> None:
        """Persist pipeline summary to JSON for audit/debug."""
        log_path.parent.mkdir(parents=True, exist_ok=True)
        payload = result.to_dict()
        log_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
