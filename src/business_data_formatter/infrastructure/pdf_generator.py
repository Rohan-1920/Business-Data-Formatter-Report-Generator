"""ReportLab PDF report generator."""

from __future__ import annotations

import io
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from business_data_formatter.models.chart_models import ChartArtifact
from business_data_formatter.models.report_models import ReportConfig, ReportContext, ReportArtifact
from business_data_formatter.utils.exceptions import PDFGenerationError

logger = logging.getLogger("business_data_formatter.pdf")


class ReportLabPDFGenerator:
    """Generate multi-page professional PDF reports with ReportLab."""

    def __init__(self, config: ReportConfig | None = None) -> None:
        self.config = config or ReportConfig.from_yaml()
        self.styles = self._build_styles()
        self._page_count = 0

    def generate(
        self,
        context: ReportContext,
        *,
        output_path: Path | None = None,
    ) -> ReportArtifact:
        """Build a complete PDF report from dynamic context."""
        if context.dataframe is None or context.dataframe.empty:
            raise PDFGenerationError("Report ke liye data available nahi hai.")

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=0.65 * inch,
            leftMargin=0.65 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.85 * inch,
            title=self.config.title,
            author=self.config.author,
        )

        story: list[Any] = []
        try:
            story.extend(self._build_cover_page(context))
            story.append(PageBreak())

            if self.config.include_executive_summary:
                story.extend(self._build_executive_summary(context))
                story.append(Spacer(1, 0.2 * inch))

            if self.config.include_dataset_summary:
                story.extend(self._build_dataset_summary(context))
                story.append(Spacer(1, 0.2 * inch))

            if self.config.include_statistical_analysis and context.statistical_summary:
                story.extend(self._build_statistical_analysis(context))
                story.append(PageBreak())

            if self.config.include_charts and context.chart_artifacts:
                story.extend(self._build_charts_section(context.chart_artifacts))
                story.append(PageBreak())

            if self.config.include_recommendations:
                story.extend(self._build_recommendations(context))

            if self.config.include_data_sample:
                story.extend(self._build_data_sample(context))

            doc.build(
                story,
                onFirstPage=self._draw_footer,
                onLaterPages=self._draw_footer,
            )
            pdf_bytes = buffer.getvalue()
            self._page_count = doc.page

            if output_path is not None:
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(pdf_bytes)
                logger.info("PDF report saved: %s", output_path)

            return ReportArtifact(
                file_path=output_path,
                pdf_bytes=pdf_bytes,
                page_count=self._page_count,
                title=self.config.title,
            )
        except PDFGenerationError:
            raise
        except Exception as exc:
            raise PDFGenerationError(
                "PDF report generate nahi ho saka.",
                details={"reason": str(exc)},
            ) from exc

    def _build_styles(self) -> dict[str, ParagraphStyle]:
        base = getSampleStyleSheet()
        primary = colors.HexColor(self.config.primary_color)
        accent = colors.HexColor(self.config.accent_color)

        return {
            "title": ParagraphStyle(
                "ReportTitle",
                parent=base["Title"],
                fontSize=26,
                leading=30,
                alignment=TA_CENTER,
                textColor=primary,
                spaceAfter=14,
            ),
            "subtitle": ParagraphStyle(
                "ReportSubtitle",
                parent=base["Normal"],
                fontSize=12,
                alignment=TA_CENTER,
                textColor=colors.grey,
                spaceAfter=8,
            ),
            "heading1": ParagraphStyle(
                "Heading1",
                parent=base["Heading1"],
                fontSize=16,
                textColor=primary,
                spaceBefore=12,
                spaceAfter=8,
            ),
            "heading2": ParagraphStyle(
                "Heading2",
                parent=base["Heading2"],
                fontSize=12,
                textColor=accent,
                spaceBefore=8,
                spaceAfter=6,
            ),
            "body": ParagraphStyle(
                "Body",
                parent=base["BodyText"],
                fontSize=10,
                leading=14,
                alignment=TA_LEFT,
            ),
            "bullet": ParagraphStyle(
                "Bullet",
                parent=base["BodyText"],
                fontSize=10,
                leading=13,
                leftIndent=14,
                bulletIndent=6,
            ),
        }

    def _draw_footer(self, canvas: Any, doc: Any) -> None:
        """Render footer on every page."""
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(self.config.accent_color))
        canvas.setLineWidth(0.5)
        canvas.line(doc.leftMargin, 0.65 * inch, doc.pagesize[0] - doc.rightMargin, 0.65 * inch)

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        footer = self.config.footer_text
        canvas.drawString(doc.leftMargin, 0.45 * inch, footer[:90])
        canvas.drawRightString(
            doc.pagesize[0] - doc.rightMargin,
            0.45 * inch,
            f"Page {canvas.getPageNumber()}",
        )
        canvas.drawCentredString(
            doc.pagesize[0] / 2,
            0.45 * inch,
            self.config.company_name,
        )
        canvas.restoreState()

    def _build_cover_page(self, context: ReportContext) -> list[Any]:
        generated = context.generated_at.strftime("%B %d, %Y %H:%M UTC")
        rows = len(context.dataframe)
        cols = len(context.dataframe.columns)
        filename = (
            context.upload_metadata.filename if context.upload_metadata else "Uploaded Dataset"
        )

        elements = [
            Spacer(1, 1.5 * inch),
            Paragraph(self.config.title, self.styles["title"]),
            Paragraph(self.config.company_name, self.styles["subtitle"]),
            Spacer(1, 0.4 * inch),
            Paragraph(f"<b>Source File:</b> {filename}", self.styles["body"]),
            Paragraph(f"<b>Generated:</b> {generated}", self.styles["body"]),
            Paragraph(f"<b>Records:</b> {rows:,} rows × {cols} columns", self.styles["body"]),
            Spacer(1, 0.3 * inch),
            Paragraph(
                "Automated business data processing, statistical analysis, and visualization report.",
                self.styles["subtitle"],
            ),
        ]
        return elements

    def _build_executive_summary(self, context: ReportContext) -> list[Any]:
        cleaning = context.cleaning_result
        stats = context.statistical_summary
        quality_score = self._compute_quality_score(context)

        bullets: list[str] = [
            f"<b>Data Quality Score:</b> {quality_score}/100",
            f"<b>Total Records Analyzed:</b> {len(context.dataframe):,}",
        ]
        if cleaning:
            bullets.extend(
                [
                    f"<b>Original Rows:</b> {cleaning.original_row_count:,} → "
                    f"<b>Cleaned Rows:</b> {cleaning.cleaned_row_count:,}",
                    f"<b>Duplicates Removed:</b> {cleaning.duplicates_removed:,}",
                    f"<b>Empty Rows Removed:</b> {cleaning.empty_rows_removed:,}",
                ]
            )
        if stats:
            bullets.append(
                f"<b>Numeric Columns:</b> {len(stats.numeric_columns)} | "
                f"<b>Categorical Columns:</b> {len(stats.categorical_columns)}"
            )
        if context.chart_artifacts:
            bullets.append(f"<b>Charts Generated:</b> {len(context.chart_artifacts)}")

        elements = [
            Paragraph("Executive Summary", self.styles["heading1"]),
            Spacer(1, 0.1 * inch),
        ]
        for bullet in bullets:
            elements.append(Paragraph(f"• {bullet}", self.styles["bullet"]))
        return elements

    def _build_dataset_summary(self, context: ReportContext) -> list[Any]:
        df = context.dataframe
        cleaning = context.cleaning_result
        meta = context.upload_metadata

        rows: list[list[str]] = [
            ["Metric", "Value"],
            ["Row Count", f"{len(df):,}"],
            ["Column Count", f"{len(df.columns):,}"],
            ["Memory Usage (approx)", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB"],
        ]
        if meta:
            rows.extend(
                [
                    ["Source Filename", meta.filename],
                    ["File Type", meta.file_type.value.upper()],
                    ["File Size", f"{meta.size_bytes / 1024:.1f} KB"],
                ]
            )
        if cleaning:
            rows.extend(
                [
                    ["Duplicates Removed", str(cleaning.duplicates_removed)],
                    ["Date Columns Standardized", ", ".join(cleaning.date_columns_standardized) or "—"],
                    ["Processing Time (ms)", f"{cleaning.duration_ms:.0f}"],
                ]
            )

        table = Table(rows, colWidths=[2.4 * inch, 4.0 * inch])
        table.setStyle(self._table_style())

        column_list = ", ".join(str(c) for c in df.columns[:20])
        if len(df.columns) > 20:
            column_list += f" … (+{len(df.columns) - 20} more)"

        return [
            Paragraph("Dataset Summary", self.styles["heading1"]),
            table,
            Spacer(1, 0.12 * inch),
            Paragraph("Columns", self.styles["heading2"]),
            Paragraph(column_list, self.styles["body"]),
        ]

    def _build_statistical_analysis(self, context: ReportContext) -> list[Any]:
        stats = context.statistical_summary
        if stats is None:
            return []

        elements: list[Any] = [
            Paragraph("Statistical Analysis", self.styles["heading1"]),
        ]

        if stats.numeric_stats:
            elements.append(Paragraph("Numeric Column Statistics", self.styles["heading2"]))
            numeric_rows = [["Column", "Count", "Mean", "Std", "Min", "Median", "Max"]]
            for column, values in stats.numeric_stats.items():
                numeric_rows.append(
                    [
                        column,
                        str(values.get("count", "")),
                        str(values.get("mean", "")),
                        str(values.get("std", "")),
                        str(values.get("min", "")),
                        str(values.get("50%", "")),
                        str(values.get("max", "")),
                    ]
                )
            table = Table(numeric_rows, repeatRows=1)
            table.setStyle(self._table_style(header=True))
            elements.append(table)
            elements.append(Spacer(1, 0.15 * inch))

        missing_rows = [["Column", "Missing %"]]
        for column, pct in sorted(stats.missing_summary.items(), key=lambda x: -x[1])[:15]:
            if pct > 0:
                missing_rows.append([column, f"{pct}%"])
        if len(missing_rows) > 1:
            elements.append(Paragraph("Missing Values by Column", self.styles["heading2"]))
            missing_table = Table(missing_rows, colWidths=[3.5 * inch, 1.5 * inch])
            missing_table.setStyle(self._table_style(header=True))
            elements.append(missing_table)

        if stats.categorical_stats:
            elements.append(Spacer(1, 0.12 * inch))
            elements.append(Paragraph("Categorical Highlights", self.styles["heading2"]))
            for column, values in list(stats.categorical_stats.items())[:3]:
                top_values = values.get("top_values", {})
                top_text = ", ".join(f"{k} ({v})" for k, v in list(top_values.items())[:5])
                elements.append(
                    Paragraph(f"<b>{column}</b> (unique: {values.get('unique', 0)}): {top_text}", self.styles["body"])
                )

        if stats.correlation_matrix is not None and not stats.correlation_matrix.empty:
            elements.append(Spacer(1, 0.12 * inch))
            elements.append(Paragraph("Correlation Matrix", self.styles["heading2"]))
            corr = stats.correlation_matrix
            corr_rows = [[""] + [str(c) for c in corr.columns]]
            for index, row in corr.iterrows():
                corr_rows.append([str(index)] + [str(round(v, 3)) for v in row.values])
            corr_table = Table(corr_rows, repeatRows=1)
            corr_table.setStyle(self._table_style(header=True))
            elements.append(corr_table)

        return elements

    def _build_charts_section(self, artifacts: list[ChartArtifact]) -> list[Any]:
        elements: list[Any] = [
            Paragraph("Charts & Visualizations", self.styles["heading1"]),
            Spacer(1, 0.1 * inch),
        ]
        for artifact in artifacts:
            elements.append(Paragraph(artifact.spec.title, self.styles["heading2"]))
            caption = (
                f"{artifact.spec.chart_type.value.upper()} chart — "
                f"{artifact.spec.x_column or 'N/A'}"
            )
            if artifact.spec.y_column:
                caption += f" vs {artifact.spec.y_column}"
            elements.append(Paragraph(caption, self.styles["body"]))

            if artifact.image_bytes:
                try:
                    image = Image(io.BytesIO(artifact.image_bytes))
                    image._restrictSize(6.5 * inch, 3.8 * inch)
                    elements.append(Spacer(1, 0.08 * inch))
                    elements.append(image)
                except Exception as exc:
                    elements.append(
                        Paragraph(f"[Chart embed failed: {exc}]", self.styles["body"])
                    )
            elements.append(Spacer(1, 0.2 * inch))
        return elements

    def _build_recommendations(self, context: ReportContext) -> list[Any]:
        recommendations = context.recommendations or ["No specific recommendations at this time."]
        elements = [
            Paragraph("Recommendations", self.styles["heading1"]),
            Spacer(1, 0.08 * inch),
        ]
        for item in recommendations:
            elements.append(Paragraph(f"• {item}", self.styles["bullet"]))
        return elements

    def _build_data_sample(self, context: ReportContext) -> list[Any]:
        sample = context.dataframe.head(self.config.sample_rows)
        display_cols = [str(c) for c in sample.columns[:8]]
        rows = [display_cols]
        for _, row in sample.iterrows():
            rows.append([self._format_cell(row[col]) for col in display_cols])

        table = Table(rows, repeatRows=1)
        table.setStyle(self._table_style(header=True, font_size=8))
        return [
            Spacer(1, 0.15 * inch),
            Paragraph("Data Sample (Cleaned)", self.styles["heading1"]),
            Paragraph(
                f"First {len(sample)} rows shown (max {self.config.sample_rows}).",
                self.styles["body"],
            ),
            Spacer(1, 0.08 * inch),
            table,
        ]

    def _table_style(self, *, header: bool = False, font_size: int = 9) -> TableStyle:
        style_commands: list[tuple[Any, ...]] = [
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), font_size),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1F2937")),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ]
        if header:
            style_commands.extend(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(self.config.primary_color)),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ]
            )
        return TableStyle(style_commands)

    @staticmethod
    def _format_cell(value: Any) -> str:
        if value is None:
            return ""
        text = str(value)
        return text if len(text) <= 40 else text[:37] + "..."

    @staticmethod
    def _compute_quality_score(context: ReportContext) -> int:
        score = 100.0
        df = context.dataframe
        cleaning = context.cleaning_result

        missing_ratio = float(df.isna().sum().sum()) / max(df.size, 1)
        score -= min(30.0, missing_ratio * 100)

        if cleaning:
            dup_ratio = cleaning.duplicates_removed / max(cleaning.original_row_count, 1)
            score -= min(20.0, dup_ratio * 100)
            score -= min(10.0, cleaning.invalid_records.invalid_row_count * 2)
            score -= min(10.0, len(cleaning.warnings) * 2)

        return max(0, min(100, int(round(score))))
