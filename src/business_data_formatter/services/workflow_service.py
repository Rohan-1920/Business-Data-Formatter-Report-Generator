"""End-to-end workflow: clean → charts → report → exports."""

from __future__ import annotations

import json
import logging
import zipfile
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

import pandas as pd

from business_data_formatter.core.cleaning_config import CleaningConfig
from business_data_formatter.core.statistics_engine import StatisticsEngine
from business_data_formatter.infrastructure.file_writer import FileWriter
from business_data_formatter.models.chart_models import ChartGenerationResult
from business_data_formatter.models.cleaning_models import CleaningResult
from business_data_formatter.models.enums import MissingStrategy
from business_data_formatter.models.report_models import ReportArtifact, ReportConfig
from business_data_formatter.models.upload_metadata import UploadMetadata
from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.services.processing_service import ProcessingService
from business_data_formatter.services.report_service import ReportService
from business_data_formatter.utils.exceptions import BusinessDataFormatterError

logger = logging.getLogger("business_data_formatter.workflow")


@dataclass
class ProcessingOptions:
    """User-selected processing options."""

    remove_duplicates: bool = True
    standardize_dates: bool = True
    missing_strategy: MissingStrategy = MissingStrategy.AUTO
    report_title: str = "Data Processing Report"

    def to_cleaning_config(self) -> CleaningConfig:
        base = CleaningConfig.from_yaml()
        return CleaningConfig(
            trim_whitespace=base.trim_whitespace,
            normalize_column_names=base.normalize_column_names,
            remove_empty_rows=base.remove_empty_rows,
            remove_duplicates=self.remove_duplicates,
            duplicate_keep=base.duplicate_keep,
            missing_strategy=self.missing_strategy,
            numeric_fill=base.numeric_fill,
            categorical_fill=base.categorical_fill,
            max_missing_ratio_for_drop_column=base.max_missing_ratio_for_drop_column,
            date_target_format=base.date_target_format,
            date_columns="auto" if self.standardize_dates else [],
            convert_numeric=base.convert_numeric,
            detect_invalid_records=base.detect_invalid_records,
        )


@dataclass
class WorkflowResult:
    """Complete pipeline output."""

    cleaning_result: CleaningResult
    chart_result: ChartGenerationResult
    report_artifact: ReportArtifact
    statistical_summary: object
    session_output_dir: Path
    cleaned_csv_bytes: bytes = b""
    cleaned_excel_bytes: bytes = b""
    charts_zip_bytes: bytes = b""
    full_bundle_bytes: bytes = b""
    warnings: list[str] = field(default_factory=list)


class WorkflowService:
    """Run the full business data processing workflow."""

    def __init__(
        self,
        *,
        processing_service: ProcessingService | None = None,
        analysis_service: AnalysisService | None = None,
        report_service: ReportService | None = None,
        statistics_engine: StatisticsEngine | None = None,
        file_writer: FileWriter | None = None,
    ) -> None:
        self.processing_service = processing_service or ProcessingService()
        self.analysis_service = analysis_service or AnalysisService()
        self.report_service = report_service or ReportService()
        self.statistics_engine = statistics_engine or StatisticsEngine()
        self.file_writer = file_writer or FileWriter()

    def run(
        self,
        dataframe: pd.DataFrame,
        *,
        session_id: str,
        output_root: Path,
        upload_metadata: UploadMetadata | None = None,
        options: ProcessingOptions | None = None,
    ) -> WorkflowResult:
        """Execute clean → stats → charts → report → file exports."""
        opts = options or ProcessingOptions()
        session_dir = output_root / session_id
        exports_dir = session_dir / "exports"
        charts_dir = session_dir / "charts"
        reports_dir = session_dir / "reports"
        for folder in (exports_dir, charts_dir, reports_dir):
            folder.mkdir(parents=True, exist_ok=True)

        warnings: list[str] = []

        try:
            cleaning = self.processing_service.process(
                dataframe,
                config=opts.to_cleaning_config(),
            )
            warnings.extend(cleaning.warnings)

            stats = self.statistics_engine.summarize(cleaning.dataframe)

            charts = self.analysis_service.generate_charts(
                cleaning.dataframe,
                output_dir=charts_dir,
            )
            warnings.extend(charts.warnings)

            report_config = ReportConfig.from_yaml()
            report_config = ReportConfig(
                title=opts.report_title,
                company_name=report_config.company_name,
                author=report_config.author,
                include_executive_summary=report_config.include_executive_summary,
                include_dataset_summary=report_config.include_dataset_summary,
                include_statistical_analysis=report_config.include_statistical_analysis,
                include_charts=report_config.include_charts,
                include_recommendations=report_config.include_recommendations,
                include_data_sample=report_config.include_data_sample,
                sample_rows=report_config.sample_rows,
                primary_color=report_config.primary_color,
                accent_color=report_config.accent_color,
                footer_text=report_config.footer_text,
            )

            report = self.report_service.build_report(
                cleaning.dataframe,
                cleaning_result=cleaning,
                chart_result=charts,
                upload_metadata=upload_metadata,
                output_path=reports_dir / "data_report.pdf",
                report_config=report_config,
            )

            cleaned_csv = self.file_writer.write_csv(
                cleaning.dataframe,
                exports_dir / "cleaned_data.csv",
            )
            cleaned_xlsx = self.file_writer.write_excel(
                cleaning.dataframe,
                exports_dir / "cleaned_data.xlsx",
            )

            summary_path = exports_dir / "processing_summary.json"
            summary_path.write_text(
                json.dumps(
                    {
                        "cleaning": cleaning.to_dict(),
                        "charts": charts.to_dict(),
                        "report_title": opts.report_title,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )

            charts_zip = self.analysis_service.export_charts_zip(charts.artifacts)
            full_bundle = self._build_full_bundle(
                exports_dir=exports_dir,
                charts_dir=charts_dir,
                reports_dir=reports_dir,
            )

            logger.info("Workflow completed for session %s", session_id)

            return WorkflowResult(
                cleaning_result=cleaning,
                chart_result=charts,
                report_artifact=report,
                statistical_summary=stats,
                session_output_dir=session_dir,
                cleaned_csv_bytes=cleaned_csv.read_bytes(),
                cleaned_excel_bytes=cleaned_xlsx.read_bytes(),
                charts_zip_bytes=charts_zip,
                full_bundle_bytes=full_bundle,
                warnings=warnings,
            )
        except BusinessDataFormatterError:
            raise
        except Exception as exc:
            raise BusinessDataFormatterError(
                "Processing workflow fail hui. Dobara try karein.",
                details={"reason": str(exc)},
            ) from exc

    @staticmethod
    def _build_full_bundle(
        *,
        exports_dir: Path,
        charts_dir: Path,
        reports_dir: Path,
    ) -> bytes:
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
            for folder, prefix in (
                (exports_dir, "exports"),
                (charts_dir, "charts"),
                (reports_dir, "reports"),
            ):
                if not folder.exists():
                    continue
                for file_path in folder.rglob("*"):
                    if file_path.is_file():
                        archive.write(file_path, f"{prefix}/{file_path.name}")
        buffer.seek(0)
        return buffer.read()
