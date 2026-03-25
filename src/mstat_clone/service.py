from __future__ import annotations

import pandas as pd

from .model import StatsOptions, StatsResult


class DescriptiveStatsService:
    def compute(self, df: pd.DataFrame, options: StatsOptions) -> StatsResult:
        work_df = df.copy()
        if not options.include_missing:
            work_df = work_df.dropna()

        summary = self._compute_summary(work_df, options)
        corr = self._compute_correlation(work_df, options)

        metadata = {
            "rows_input": len(df),
            "rows_used": len(work_df),
            "columns": list(work_df.columns),
            "missing_strategy": "keep" if options.include_missing else "drop",
        }
        return StatsResult(summary_table=summary, correlation_matrix=corr, metadata=metadata)

    def _compute_summary(self, df: pd.DataFrame, options: StatsOptions) -> pd.DataFrame:
        base = pd.DataFrame(
            {
                "count": df.count(),
                "missing": df.isna().sum(),
                "mean": df.mean(numeric_only=True),
                "median": df.median(numeric_only=True),
                "std": df.std(numeric_only=True),
                "variance": df.var(numeric_only=True),
                "min": df.min(numeric_only=True),
                "max": df.max(numeric_only=True),
                "skewness": df.skew(numeric_only=True),
                "kurtosis": df.kurt(numeric_only=True),
            }
        )

        for p in options.percentiles:
            label = f"p{int(p * 100)}"
            base[label] = df.quantile(p, numeric_only=True)

        return base.round(options.round_digits)

    def _compute_correlation(self, df: pd.DataFrame, options: StatsOptions) -> pd.DataFrame:
        corr = df.corr(numeric_only=True)
        return corr.round(options.round_digits)
