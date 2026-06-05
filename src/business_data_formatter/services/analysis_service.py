"""Analysis service — chart generation and export."""

from __future__ import annotations

import io
import logging
import time
import zipfile
from pathlib import Path

import pandas as pd

from business_data_formatter.core.chart_config import ChartConfig
from business_data_formatter.core.chart_selector import ChartSelector
from business_data_formatter.infrastructure.chart_renderer import ChartRenderer
from business_data_formatter.models.chart_models import ChartArtifact, ChartGenerationResult, ChartSpec
from business_data_formatter.utils.exceptions import AnalysisError, ChartGenerationError

logger = logging.getLogger("business_data_formatter.analysis")


class AnalysisService:
    """Generate, save, and export charts from a cleaned dataframe."""

    def __init__(
        self,
        *,
        config: ChartConfig | None = None,
        selector: ChartSelector | None = None,
        renderer: ChartRenderer | None = None,
    ) -> None:
        self.config = config or ChartConfig.from_yaml()
        self.selector = selector or ChartSelector(self.config)
        self.renderer = renderer or ChartRenderer(self.config)

    def select_charts(self, dataframe: pd.DataFrame) -> list[ChartSpec]:
        """Return chart specs without rendering."""
        return self.selector.select_charts(dataframe)

    def generate_charts(
        self,
        dataframe: pd.DataFrame,
        *,
        output_dir: Path | None = None,
        specs: list[ChartSpec] | None = None,
    ) -> ChartGenerationResult:
        """Generate charts, save PNG files, and return artifacts."""
        if dataframe is None or dataframe.empty:
            raise AnalysisError("Chart generation ke liye data available nahi hai.")

        start = time.perf_counter()
        warnings: list[str] = []
        chart_specs = specs or self.selector.select_charts(dataframe)

        if not chart_specs:
            warnings.append("Is dataset ke liye koi suitable chart nahi bana.")
            return ChartGenerationResult(
                artifacts=[],
                specs=[],
                warnings=warnings,
                output_dir=output_dir,
                duration_ms=0.0,
            )

        if len(dataframe) > self.config.large_dataset_row_threshold:
            warnings.append(
                f"Large dataset ({len(dataframe)} rows) — charts aggregated/sampled for performance."
            )

        charts_dir = None
        if output_dir is not None:
            charts_dir = output_dir / "charts"
            charts_dir.mkdir(parents=True, exist_ok=True)

        artifacts: list[ChartArtifact] = []
        for index, spec in enumerate(chart_specs):
            try:
                file_path = None
                if charts_dir is not None:
                    file_path = charts_dir / self._build_filename(spec, index)
                artifact = self.renderer.render(spec, dataframe, output_path=file_path)
                artifacts.append(artifact)
            except ChartGenerationError as exc:
                warnings.append(exc.message)
                logger.warning("Chart skipped: %s", exc.message)

        duration_ms = (time.perf_counter() - start) * 1000
        logger.info("Generated %s chart(s) in %.2f ms", len(artifacts), duration_ms)

        return ChartGenerationResult(
            artifacts=artifacts,
            specs=chart_specs,
            warnings=warnings,
            output_dir=charts_dir,
            duration_ms=round(duration_ms, 2),
        )

    def export_charts_zip(self, artifacts: list[ChartArtifact]) -> bytes:
        """Bundle chart PNG files into a ZIP archive."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
            for index, artifact in enumerate(artifacts):
                if not artifact.image_bytes:
                    continue
                filename = artifact.filename if artifact.filename else f"chart_{index}.png"
                archive.writestr(filename, artifact.image_bytes)
        buffer.seek(0)
        return buffer.read()

    @staticmethod
    def _build_filename(spec: ChartSpec, index: int) -> str:
        safe_x = (spec.x_column or "x").replace(" ", "_")
        safe_y = (spec.y_column or "count").replace(" ", "_")
        return f"{index + 1:02d}_{spec.chart_type.value}_{safe_x}_{safe_y}.png"
