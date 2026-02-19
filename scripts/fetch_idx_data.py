#!/usr/bin/env python3
"""Fetches IDX fundamentals from Yahoo Finance and stores them in Parquet + DuckDB cache."""

from __future__ import annotations

import argparse
import pathlib
from datetime import datetime, timezone

import duckdb
import pandas as pd
import yfinance as yf


def fetch_snapshot(universe_path: pathlib.Path, output_parquet: pathlib.Path, cache_db: pathlib.Path) -> None:
    tickers = pd.read_csv(universe_path)
    frames = []
    for _, row in tickers.iterrows():
        ticker = row["ticker"] + ".JK"
        info = yf.Ticker(ticker).info
        frames.append({
            "ticker": row["ticker"],
            "name": row["name"],
            "sector": row["sector"],
            "currency": info.get("currency"),
            "pe_ratio": info.get("trailingPE"),
            "eps_ttm": info.get("trailingEps"),
            "roe": info.get("returnOnEquity"),
            "revenue_ttm": info.get("totalRevenue"),
            "net_income_ttm": info.get("netIncomeToCommon"),
            "eps_quarterly_growth": info.get("earningsQuarterlyGrowth"),
            "revenue_quarterly_growth": info.get("revenueQuarterlyGrowth"),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        })

    df = pd.DataFrame(frames)
    output_parquet.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_parquet, index=False)

    cache_db.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(cache_db) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS fundamentals AS SELECT * FROM df LIMIT 0;")
        conn.execute("DELETE FROM fundamentals;")
        conn.execute("INSERT INTO fundamentals SELECT * FROM df;")

    print(f"Saved {len(df)} rows to {output_parquet}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--universe", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, default=pathlib.Path("data/idx/latest.parquet"))
    parser.add_argument("--cache", type=pathlib.Path, default=pathlib.Path("data/idx/cache.duckdb"))
    args = parser.parse_args()

    fetch_snapshot(args.universe, args.output, args.cache)


if __name__ == "__main__":
    main()
