"""Matplotlib chart rendering engine."""

from __future__ import annotations

import io
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from business_data_formatter.core.chart_config import ChartConfig
from business_data_formatter.models.chart_models import ChartArtifact, ChartSpec
from business_data_formatter.models.enums import ChartType
from business_data_formatter.utils.chart_helpers import aggregate_for_chart, prepare_working_frame
from business_data_formatter.utils.exceptions import ChartGenerationError

logger = logging.getLogger("business_data_formatter.charts")


class ChartRenderer:
    """Render professional charts and export as PNG."""

    def __init__(self, config: ChartConfig | None = None) -> None:
        self.config = config or ChartConfig.from_yaml()

    def render(
        self,
        spec: ChartSpec,
        dataframe: pd.DataFrame,
        *,
        output_path: Path | None = None,
    ) -> ChartArtifact:
        """Render a chart from spec and optionally save to disk."""
        working, was_sampled = prepare_working_frame(
            dataframe,
            max_rows=self.config.aggregation_sample_rows,
        )

        try:
            plt.style.use(self.config.style)
        except OSError:
            plt.style.use("default")

        fig, ax = plt.subplots(figsize=self.config.figsize, dpi=self.config.dpi)

        try:
            if spec.chart_type == ChartType.BAR:
                self._render_bar(ax, spec, working)
            elif spec.chart_type == ChartType.PIE:
                self._render_pie(ax, spec, working)
            elif spec.chart_type == ChartType.LINE:
                self._render_line(ax, spec, working)
            else:
                raise ChartGenerationError(
                    f"Unsupported chart type: {spec.chart_type}",
                    details={"chart_type": spec.chart_type.value},
                )

            if was_sampled:
                ax.set_title(f"{spec.title}\n(sampled dataset)", fontsize=self.config.title_fontsize)
            else:
                ax.set_title(spec.title, fontsize=self.config.title_fontsize)

            ax.tick_params(labelsize=self.config.label_fontsize)
            fig.tight_layout()

            image_bytes = self._figure_to_bytes(fig)
            width_px, height_px = self._figure_pixel_size(fig)

            if output_path is not None:
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(image_bytes)
                logger.info("Chart saved: %s", output_path)

            return ChartArtifact(
                spec=spec,
                file_path=output_path,
                image_bytes=image_bytes,
                width_px=width_px,
                height_px=height_px,
            )
        except ChartGenerationError:
            raise
        except Exception as exc:
            raise ChartGenerationError(
                f"Chart render failed: {spec.title}",
                details={"reason": str(exc), "spec": spec.to_dict()},
            ) from exc
        finally:
            plt.close(fig)

    def _render_bar(self, ax: plt.Axes, spec: ChartSpec, dataframe: pd.DataFrame) -> None:
        if spec.x_column is None:
            raise ChartGenerationError("Bar chart requires x_column.")

        if spec.y_column is None:
            counts = dataframe[spec.x_column].value_counts().head(self.config.max_categories_bar)
            if self._is_numeric_column(dataframe, spec.x_column) and counts.size > 15:
                counts = self._bin_numeric_series(dataframe[spec.x_column])
            colors = self.config.color_palette[: len(counts)]
            ax.bar(counts.index.astype(str), counts.values, color=colors)
            ax.set_xlabel(spec.x_column)
            ax.set_ylabel("Count")
            self._rotate_labels(ax)
            return

        aggregated = aggregate_for_chart(
            dataframe,
            x_column=spec.x_column,
            y_column=spec.y_column,
            aggregation=spec.aggregation,
        )
        aggregated = aggregated.head(self.config.max_categories_bar)
        colors = self.config.color_palette[: len(aggregated)]
        ax.bar(
            aggregated[spec.x_column].astype(str),
            aggregated[spec.y_column],
            color=colors,
        )
        ax.set_xlabel(spec.x_column)
        ax.set_ylabel(spec.y_column)
        self._rotate_labels(ax)

    def _render_pie(self, ax: plt.Axes, spec: ChartSpec, dataframe: pd.DataFrame) -> None:
        if spec.x_column is None:
            raise ChartGenerationError("Pie chart requires x_column.")

        counts = dataframe[spec.x_column].value_counts().head(self.config.max_categories_pie)
        if counts.empty:
            raise ChartGenerationError("Pie chart data is empty.")

        colors = self.config.color_palette[: len(counts)]
        ax.pie(
            counts.values,
            labels=counts.index.astype(str),
            autopct="%1.1f%%",
            startangle=140,
            colors=colors,
            textprops={"fontsize": self.config.label_fontsize},
        )
        ax.axis("equal")

    def _render_line(self, ax: plt.Axes, spec: ChartSpec, dataframe: pd.DataFrame) -> None:
        if spec.x_column is None or spec.y_column is None:
            raise ChartGenerationError("Line chart requires x_column and y_column.")

        aggregated = aggregate_for_chart(
            dataframe,
            x_column=spec.x_column,
            y_column=spec.y_column,
            aggregation=spec.aggregation,
        )
        if len(aggregated) > self.config.max_line_points:
            aggregated = aggregated.head(self.config.max_line_points)

        x_values = aggregated[spec.x_column]
        if self._is_numeric_column(aggregated, spec.x_column):
            sort_idx = np.argsort(x_values.astype(float))
            x_values = x_values.iloc[sort_idx]
            y_values = aggregated[spec.y_column].iloc[sort_idx]
        else:
            y_values = aggregated[spec.y_column]

        ax.plot(
            x_values.astype(str),
            y_values,
            color=self.config.color_palette[0],
            linewidth=2.2,
            marker="o",
            markersize=4,
        )
        ax.set_xlabel(spec.x_column)
        ax.set_ylabel(spec.y_column)
        self._rotate_labels(ax)
        ax.grid(True, alpha=0.3)

    def _bin_numeric_series(self, series: pd.Series) -> pd.Series:
        clean = pd.to_numeric(series, errors="coerce").dropna()
        if clean.empty:
            return pd.Series(dtype=float)
        bins = min(10, max(3, int(np.sqrt(len(clean)))))
        return pd.cut(clean, bins=bins).value_counts().sort_index()

    @staticmethod
    def _is_numeric_column(dataframe: pd.DataFrame, column: str) -> bool:
        return pd.api.types.is_numeric_dtype(dataframe[column])

    @staticmethod
    def _rotate_labels(ax: plt.Axes) -> None:
        for label in ax.get_xticklabels():
            label.set_rotation(35)
            label.set_ha("right")

    def _figure_to_bytes(self, fig: plt.Figure) -> bytes:
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=self.config.dpi, bbox_inches="tight")
        buffer.seek(0)
        return buffer.read()

    @staticmethod
    def _figure_pixel_size(fig: plt.Figure) -> tuple[int, int]:
        width_in, height_in = fig.get_size_inches()
        dpi = fig.get_dpi()
        return int(width_in * dpi), int(height_in * dpi)
