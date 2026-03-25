import pandas as pd

from src.mstat_clone.model import StatsOptions
from src.mstat_clone.service import DescriptiveStatsService


def test_compute_summary_contains_mean_and_variance():
    df = pd.DataFrame({"x": [1, 2, 3, 4], "y": [2, 4, 6, 8]})
    service = DescriptiveStatsService()
    result = service.compute(df, StatsOptions(round_digits=2))

    assert "mean" in result.summary_table.columns
    assert "variance" in result.summary_table.columns
    assert result.summary_table.loc["x", "mean"] == 2.5
    assert result.correlation_matrix.loc["x", "y"] == 1.0
