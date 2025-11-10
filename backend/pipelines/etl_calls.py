"""
Standardize -> geocode (if needed) -> write to PostGIS with tract/bg placeholders.
Requires: PostGIS enabled DB and call_events table from ORM.
Usage:
  python -m pipelines.etl_calls --input ./data/raw/calls.csv
"""
import os
import io
import argparse
import pandas as pd
from sqlalchemy import text
from db import engine
from services.geocoder import batch_geocode

def read_calls(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    if "timestamp" not in df.columns:
        raise ValueError("timestamp column missing")
    df["ts"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    if "lon" not in df.columns or "lat" not in df.columns:
        coords = batch_geocode(df["address"].fillna("").tolist())
        df["lon"] = [c[0] for c in coords]
        df["lat"] = [c[1] for c in coords]
    df["call_type"] = df.get("call_type", "unknown")
    df["source"] = df.get("source", "unknown")
    df["hour_of_week"] = df["ts"].dt.dayofweek * 24 + df["ts"].dt.hour
    df = df.dropna(subset=["ts", "lon", "lat"])
    return df[["ts", "lon", "lat", "call_type", "source", "hour_of_week"]]

def write_postgis(df: pd.DataFrame) -> int:
    rows = 0
    with engine.begin() as conn:
        stmt = text("""
            INSERT INTO call_events (ts, source, call_type, geom)
            VALUES (:ts, :source, :call_type, ST_SetSRID(ST_MakePoint(:lon,:lat),4326))
        """)
        for _, r in df.iterrows():
            conn.execute(stmt, {
                "ts": r["ts"].to_pydatetime(),
                "source": str(r["source"]),
                "call_type": str(r["call_type"]),
                "lon": float(r["lon"]),
                "lat": float(r["lat"]),
            })
            rows += 1
    return rows

if
