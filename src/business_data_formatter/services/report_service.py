"""PDF report generation service."""

from __future__ import annotations

import logging
import time
from pathlib import Path

import pandas as pd

from business_data_formatter.core.statistics_engine import StatisticsEngine
from business_data_formatter.infrastructure.pdf_generator import ReportLabPDFGenerator
from business_data_formatter.models.chart_models import ChartArtifact, ChartGenerationResult
from business_data_formatter.models.cleaning_models import CleaningResult
from business_data_formatter.models.report_models import (
    ReportArtifact,
    ReportConfig,
    ReportContext,
    StatisticalSummary,
)
from business_data_formatter.models.upload_metadata import UploadMetadata
from business_data_formatter.utils.exceptions import PDFGenerationError

logger = logging.getLogger("business_data_formatter.report")


class ReportService:
    """Orchestrate statistics, recommendations, and PDF generation."""

    def __init__(
        self,
        *,
        config: ReportConfig | None = None,
        statistics_engine: StatisticsEngine | None = None,
        pdf_generator: ReportLabPDFGenerator | None = None,
    ) -> None:
        self.config = config or ReportConfig.from_yaml()
        self.statistics_engine = statistics_engine or StatisticsEngine()
        self.pdf_generator = pdf_generator or ReportLabPDFGenerator(self.config)

    def build_report(
        self,
        dataframe: pd.DataFrame,
        *,
        cleaning_result: CleaningResult | None = None,
        chart_result: ChartGenerationResult | None = None,
        chart_artifacts: list[ChartArtifact] | None = None,
        upload_metadata: UploadMetadata | None = None,
        output_path: Path | None = None,
        report_config: ReportConfig | None = None,
    ) -> ReportArtifact:
        """Generate a full PDF report with all configured sections."""
        if dataframe is None or dataframe.empty:
            raise PDFGenerationError("Report ke liye cleaned data available nahi hai.")

        start = time.perf_counter()
        config = report_config or self.config
        generator = self.pdf_generator if report_config is None else ReportLabPDFGenerator(config)

        stats = self.statistics_engine.summarize(dataframe)
        artifacts = chart_artifacts or []
        if chart_result is not None:
            artifacts = chart_result.artifacts

        context = ReportContext(
            dataframe=dataframe,
            cleaning_result=cleaning_result,
            statistical_summary=stats,
            chart_artifacts=artifacts,
            upload_metadata=upload_metadata,
            recommendations=self.build_recommendations(
                dataframe=dataframe,
                cleaning_result=cleaning_result,
                statistical_summary=stats,
                chart_count=len(artifacts),
            ),
        )

        try:
            artifact = generator.generate(context, output_path=output_path)
            elapsed = (time.perf_counter() - start) * 1000
            logger.info("PDF report generated in %.2f ms (%s pages)", elapsed, artifact.page_count)
            return artifact
        except PDFGenerationError:
            raise
        except Exception as exc:
            raise PDFGenerationError(
                "Report service PDF generation fail hui.",
                details={"reason": str(exc)},
            ) from exc

    def build_recommendations(
        self,
        *,
        dataframe: pd.DataFrame,
        cleaning_result: CleaningResult | None = None,
        statistical_summary: StatisticalSummary | None = None,
        chart_count: int = 0,
    ) -> list[str]:
        """Generate dynamic recommendations from data quality signals."""
        recommendations: list[str] = []

        if cleaning_result:
            if cleaning_result.duplicates_removed > 0:
                recommendations.append(
                    f"Source system mein {cleaning_result.duplicates_removed} duplicate records "
                    "thin — upstream deduplication implement karein."
                )
            if cleaning_result.empty_rows_removed > 0:
                recommendations.append(
                    "Empty rows export se pehle filter karein taake processing fast ho."
                )
            if cleaning_result.invalid_records.invalid_row_count > 0:
                recommendations.append(
                    f"{cleaning_result.invalid_records.invalid_row_count} invalid records "
                    "review karein — flagged rows data sample mein dekhein."
                )
            for warning in cleaning_result.warnings[:3]:
                recommendations.append(f"Data quality: {warning}")

        if statistical_summary:
            high_missing = [
                col
                for col, pct in statistical_summary.missing_summary.items()
                if pct > 20.0
            ]
            if high_missing:
                recommendations.append(
                    f"High missing values in columns: {', '.join(high_missing[:5])}. "
                    "Mandatory fields enforce karein at data entry."
                )

        if chart_count == 0:
            recommendations.append(
                "Additional numeric/categorical columns add karein taake richer visualizations ban saken."
            )
        else:
            recommendations.append(
                f"{chart_count} chart(s) generated — executive reviews ke liye monthly PDF reports schedule karein."
            )

        if len(dataframe) > 5000:
            recommendations.append(
                "Large dataset detected — scheduled batch processing aur columnar storage consider karein."
            )

        if not recommendations:
            recommendations.append(
                "Data quality acceptable hai — current ingestion pipeline maintain karein."
            )

        return recommendations[:8]
