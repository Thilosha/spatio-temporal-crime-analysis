"""
Aggregate call counts per tract per hour and add seasonality/lag features.
Usage:
  python -m pipelines.build_features --start 2025-01-01 --end 2025-02-01 --out ./data/features/tract_hourly.parquet
"""
import argparse
import pandas as pd
from sqlalchemy import text
from db import engine
from services.seasonality import add_hour_of_week, add_holidays, add_lags

def fetch_counts(start: str, end: str) -> pd.DataFrame:
    sql = text("""
        WITH calls AS (
          SELECT date_trunc('hour', ts) AS t, tract
          FROM call_events
          WHERE ts >= :start AND ts < :end
        )
        SELECT t, tract, COUNT(*)::int AS y
        FROM calls
        GROUP BY 1,2
        ORDER BY 1,2
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"start": start, "end": end}).mappings().all()
    df = pd.DataFrame(rows)
    return df

def assemble(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    # Ensure datetime
    df["t"] = pd.to_datetime(df["t"], utc=True)
    df = df.sort_values(["tract", "t"]).reset_index(drop=True)
    # Seasonality features
    f = df.rename(columns={"t": "ts"}).copy()
    f = add_hour_of_week(f, "ts")
    f = add_holidays(f, "ts", "US")
    f = f.rename(columns={"ts": "t"})
    # Lags per tract
    f = add_lags(f, ["tract"], "t", "y", lags=(1, 24, 168))
    return f

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    df = fetch_counts(args.start, args.end)
    feats = assemble(df)
    feats.to_parquet(args.out, index=False)
    print(f"features_rows,{len(feats)}")
