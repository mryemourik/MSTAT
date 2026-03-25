from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .model import DatasetModel, StatsOptions, StatsResult
from .service import DescriptiveStatsService


class ResultsExporter:
    def export(self, result: StatsResult, fmt: str, destination: str) -> str:
        dest = Path(destination)
        fmt = fmt.lower()

        if fmt == "csv":
            result.summary_table.to_csv(dest, index=True)
            return str(dest)

        if fmt == "xlsx":
            with pd.ExcelWriter(dest) as writer:
                result.summary_table.to_excel(writer, sheet_name="summary")
                result.correlation_matrix.to_excel(writer, sheet_name="correlation")
            return str(dest)

        if fmt == "json":
            payload = {
                "summary": result.summary_table.reset_index().to_dict(orient="records"),
                "correlation": result.correlation_matrix.reset_index().to_dict(orient="records"),
                "metadata": result.metadata,
            }
            dest.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            return str(dest)

        raise ValueError("Format d'export non supporté. Choisissez csv, xlsx ou json.")


class StatsController:
    def __init__(self) -> None:
        self.dataset_model = DatasetModel()
        self.stats_service = DescriptiveStatsService()
        self.exporter = ResultsExporter()
        self.latest_result: StatsResult | None = None

    def import_dataset(self, path: str) -> None:
        self.dataset_model.load(path)

    def preview(self, rows: int = 10):
        return self.dataset_model.preview(rows)

    def numeric_columns(self) -> list[str]:
        return self.dataset_model.get_numeric_columns()

    def compute_stats(self, columns: list[str], options: StatsOptions) -> StatsResult:
        selected = self.dataset_model.select_columns(columns)
        result = self.stats_service.compute(selected, options)
        self.latest_result = result
        return result

    def export_results(self, fmt: str, path: str) -> str:
        if self.latest_result is None:
            raise ValueError("Aucun résultat à exporter.")
        return self.exporter.export(self.latest_result, fmt, path)
