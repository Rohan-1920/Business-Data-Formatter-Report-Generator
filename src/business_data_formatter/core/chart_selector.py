"""Automatic column detection and dynamic chart selection."""

from __future__ import annotations

import pandas as pd

from business_data_formatter.core.chart_config import ChartConfig
from business_data_formatter.models.chart_models import ChartSpec
from business_data_formatter.models.enums import ChartType
from business_data_formatter.utils.chart_helpers import (
    get_categorical_columns,
    get_datetime_columns,
    get_numeric_columns,
    unique_count,
)


class ChartSelector:
    """Select appropriate charts based on dataframe structure."""

    def __init__(self, config: ChartConfig | None = None) -> None:
        self.config = config or ChartConfig.from_yaml()

    def select_charts(self, dataframe: pd.DataFrame) -> list[ChartSpec]:
        """Build chart specifications from column types and cardinality."""
        if dataframe.empty:
            return []

        specs: list[ChartSpec] = []
        numeric_cols = get_numeric_columns(dataframe)
        categorical_cols = get_categorical_columns(dataframe)
        datetime_cols = get_datetime_columns(dataframe)

        specs.extend(self._line_charts(dataframe, datetime_cols, numeric_cols))
        specs.extend(self._categorical_charts(dataframe, categorical_cols, numeric_cols))
        specs.extend(self._numeric_distribution_charts(dataframe, numeric_cols))

        deduped = self._deduplicate_specs(specs)
        return deduped[: self.config.max_charts]

    def _line_charts(
        self,
        dataframe: pd.DataFrame,
        datetime_cols: list[str],
        numeric_cols: list[str],
    ) -> list[ChartSpec]:
        specs: list[ChartSpec] = []
        for date_col in datetime_cols:
            for num_col in numeric_cols:
                if date_col == num_col:
                    continue
                specs.append(
                    ChartSpec(
                        chart_type=ChartType.LINE,
                        title=f"{num_col} Over Time",
                        x_column=date_col,
                        y_column=num_col,
                        aggregation="sum",
                        reason="Datetime + numeric column detected",
                    )
                )
                if len(specs) >= 2:
                    return specs

        if len(numeric_cols) >= 2:
            specs.append(
                ChartSpec(
                    chart_type=ChartType.LINE,
                    title=f"{numeric_cols[1]} Trend by {numeric_cols[0]}",
                    x_column=numeric_cols[0],
                    y_column=numeric_cols[1],
                    aggregation="mean",
                    reason="Two numeric columns — trend line",
                )
            )
        return specs

    def _categorical_charts(
        self,
        dataframe: pd.DataFrame,
        categorical_cols: list[str],
        numeric_cols: list[str],
    ) -> list[ChartSpec]:
        specs: list[ChartSpec] = []
        for cat_col in categorical_cols:
            cardinality = unique_count(dataframe[cat_col])
            if cardinality < 2:
                continue

            if numeric_cols and cardinality <= self.config.max_categories_bar:
                value_col = numeric_cols[0]
                specs.append(
                    ChartSpec(
                        chart_type=ChartType.BAR,
                        title=f"{value_col} by {cat_col}",
                        x_column=cat_col,
                        y_column=value_col,
                        aggregation="sum",
                        reason="Category + numeric — grouped bar chart",
                    )
                )

            if cardinality <= self.config.max_categories_pie:
                specs.append(
                    ChartSpec(
                        chart_type=ChartType.PIE,
                        title=f"Distribution of {cat_col}",
                        x_column=cat_col,
                        y_column=None,
                        aggregation="count",
                        reason="Low cardinality category — pie chart",
                    )
                )
            elif cardinality <= self.config.max_categories_bar:
                specs.append(
                    ChartSpec(
                        chart_type=ChartType.BAR,
                        title=f"Count by {cat_col}",
                        x_column=cat_col,
                        y_column=None,
                        aggregation="count",
                        reason="Category frequency bar chart",
                    )
                )
        return specs

    def _numeric_distribution_charts(
        self,
        dataframe: pd.DataFrame,
        numeric_cols: list[str],
    ) -> list[ChartSpec]:
        specs: list[ChartSpec] = []
        for num_col in numeric_cols:
            cardinality = unique_count(dataframe[num_col])
            if cardinality < 2:
                continue
            if cardinality <= self.config.max_categories_bar:
                specs.append(
                    ChartSpec(
                        chart_type=ChartType.BAR,
                        title=f"Distribution of {num_col}",
                        x_column=num_col,
                        y_column=None,
                        aggregation="count",
                        reason="Numeric column with limited unique values",
                    )
                )
            else:
                specs.append(
                    ChartSpec(
                        chart_type=ChartType.BAR,
                        title=f"{num_col} Summary (Binned)",
                        x_column=num_col,
                        y_column=None,
                        aggregation="count",
                        reason="Numeric column — binned bar chart",
                    )
                )
        return specs

    @staticmethod
    def _deduplicate_specs(specs: list[ChartSpec]) -> list[ChartSpec]:
        seen: set[tuple[str, str | None, str | None]] = set()
        unique: list[ChartSpec] = []
        for spec in specs:
            key = (spec.chart_type.value, spec.x_column, spec.y_column)
            if key in seen:
                continue
            seen.add(key)
            unique.append(spec)
        return unique
