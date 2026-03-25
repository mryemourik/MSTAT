from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass
class StatsOptions:
    include_missing: bool = False
    round_digits: int = 4
    percentiles: list[float] = field(default_factory=lambda: [0.25, 0.5, 0.75])


@dataclass
class StatsResult:
    summary_table: pd.DataFrame
    correlation_matrix: pd.DataFrame
    metadata: dict[str, Any]


class DatasetModel:
    def __init__(self) -> None:
        self.dataframe: pd.DataFrame | None = None
        self.path: Path | None = None

    def load(self, path: str) -> None:
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        if suffix in {".csv", ".txt"}:
            self.dataframe = pd.read_csv(file_path)
        elif suffix in {".xlsx", ".xls"}:
            self.dataframe = pd.read_excel(file_path)
        else:
            raise ValueError("Format non supporté. Utilisez CSV, TXT, XLSX ou XLS.")

        self.path = file_path

    def preview(self, rows: int = 10) -> pd.DataFrame:
        if self.dataframe is None:
            raise ValueError("Aucune donnée chargée.")
        return self.dataframe.head(rows)

    def get_numeric_columns(self) -> list[str]:
        if self.dataframe is None:
            return []
        numeric_df = self.dataframe.select_dtypes(include=["number"])
        return list(numeric_df.columns)

    def select_columns(self, cols: list[str]) -> pd.DataFrame:
        if self.dataframe is None:
            raise ValueError("Aucune donnée chargée.")
        if not cols:
            raise ValueError("Sélectionnez au moins une variable.")
        return self.dataframe.loc[:, cols].copy()
