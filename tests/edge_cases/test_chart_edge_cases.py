"""Edge case tests for chart generation."""

from __future__ import annotations

import pandas as pd
import pytest

from business_data_formatter.services.analysis_service import AnalysisService
from business_data_formatter.utils.exceptions import AnalysisError

pytestmark = [pytest.mark.edge]


def test_empty_dataframe_raises(analysis_service: AnalysisService) -> None:
    with pytest.raises(AnalysisError):
        analysis_service.generate_charts(pd.DataFrame())


def test_single_column_no_crash(analysis_service: AnalysisService) -> None:
    df = pd.DataFrame({"only_col": ["a", "b", "c"]})
    result = analysis_service.generate_charts(df)
    assert isinstance(result.warnings, list)


def test_all_numeric_generates_charts(analysis_service: AnalysisService) -> None:
    df = pd.DataFrame({"x": [1, 2, 3], "y": [10, 20, 30]})
    result = analysis_service.generate_charts(df)
    assert len(result.artifacts) >= 1


def test_large_dataset_emits_warning(analysis_service: AnalysisService) -> None:
    df = pd.DataFrame(
        {
            "region": ["A", "B"] * 3000,
            "amount": list(range(6000)),
        }
    )
    result = analysis_service.generate_charts(df)
    assert any("Large dataset" in w for w in result.warnings)
