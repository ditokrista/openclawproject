from __future__ import annotations

import json
import pathlib
from typing import Any

import duckdb
import pandas as pd

from .base import AgentBase


class ScreenerAgent(AgentBase):
    def load_data(self) -> pd.DataFrame:
        data_path = pathlib.Path(self.config["data_path"])
        if data_path.suffix == ".parquet" and data_path.exists():
            return pd.read_parquet(data_path)
        cache_db = pathlib.Path(self.config.get("cache_db", "data/idx/cache.duckdb"))
        with duckdb.connect(cache_db) as conn:
            return conn.execute("SELECT * FROM fundamentals").df()

    def run(self, payload: dict[str, Any], state_path: pathlib.Path | None = None) -> dict[str, Any]:
        df = self.load_data()
        benchmarks = self.config.get("sector_benchmarks", {})

        sectors = []
        for sector, group in df.groupby("sector"):
            bench = benchmarks.get(sector, benchmarks.get("default", {}))
            filtered = group.dropna(subset=["eps_quarterly_growth", "roe", "pe_ratio"])
            filtered = filtered[
                (filtered["pe_ratio"].between(bench.get("pe_lower", 0), bench.get("pe_upper", 40)))
                & (filtered["eps_quarterly_growth"] >= bench.get("eps_qoq_min", 0))
                & (filtered["roe"] >= bench.get("roe_min", 0.1))
            ]
            filtered = filtered.sort_values(by=["eps_quarterly_growth", "roe"], ascending=False).head(3)
            sectors.append({
                "sector": sector,
                "benchmarks": bench,
                "candidates": filtered.to_dict(orient="records"),
            })

        screener_payload = {
            "timestamp": payload["timestamp"],
            "sector_results": sectors,
        }
        system_prompt = self.config["system_prompt"]
        user_content = json.dumps(screener_payload, indent=2)
        text = self.call_model(
            model=self.config["model"],
            system_prompt=system_prompt,
            user_content=user_content,
        )
        result = {
            "agent": "screener",
            "timestamp": payload["timestamp"],
            "input": screener_payload,
            "output": text,
        }
        if state_path:
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(text)
        self.log(result)
        return result
