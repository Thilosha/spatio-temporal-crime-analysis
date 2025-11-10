"""
Load SDoH features for tracts or block groups.
Usage:
  python -m pipelines.etl_sdoh --tract ./data/raw/sdoh_tract.csv
  python -m pipelines.etl_sdoh --bg ./data/raw/sdoh_bg.csv
"""
import argparse
import pandas as pd
from sqlalchemy import text
from db import engine
from services.sdoh_loader import load_sdoh_tract, load_sdoh_bg

def write_sdoh_tract(df: pd.DataFrame) -> int:
    rows = 0
    with engine.begin() as conn:
        stmt = text("""
            INSERT INTO sdoh_tract (tract, median_income, housing_instability, transit_access, green_space_pct, population)
            VALUES (:tract, :median_income, :housing_instability, :transit_access, :green_space_pct, :population)
            ON CONFLICT (tract) DO UPDATE SET
              median_income=EXCLUDED.median_income,
              housing_instability=EXCLUDED.housing_instability,
              transit_access=EXCLUDED.transit_access,
              green_space_pct=EXCLUDED.green_space_pct,
              population=EXCLUDED.population
        """)
        for _, r in df.iterrows():
            conn.execute(stmt, r.to_dict())
            rows += 1
    return rows

def write_sdoh_bg(df: pd.DataFrame) -> int:
    rows = 0
    with engine.begin() as conn:
        stmt = text("""
            INSERT INTO sdoh_bg (bg, median_income, housing_instability, transit_access, green_space_pct, population)
            VALUES (:bg, :median_income, :housing_instability, :transit_access, :green_space_pct, :population)
            ON CONFLICT (bg) DO UPDATE SET
              median_income=EXCLUDED.median_income,
              housing_instability=EXCLUDED.housing_instability,
              transit_access=EXCLUDED.transit_access,
              green_space_pct=EXCLUDED.green_space_pct,
              population=EXCLUDED.population
        """)
        for _, r in df.iterrows():
            conn.execute(stmt, r.to_dict())
            rows += 1
    return rows

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tract", help="Path to tract-level SDoH CSV/Parquet")
    ap.add_argument("--bg", help="Path to block-group SDoH CSV/Parquet")
    args = ap.parse_args()
    if args.tract:
        df = load_sdoh_tract(args.tract)
        print(f"sdoh_tract_loaded,{write_sdoh_tract(df)}")
    if args.bg:
        df = load_sdoh_bg(args.bg)
        print(f"sdoh_bg_loaded,{write_sdoh_bg(df)}")
