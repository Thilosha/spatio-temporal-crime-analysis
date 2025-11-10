"""
Daily job: fetch recent points -> KDE polygons -> write GeoJSON file.
Usage:
  python -m pipelines.hotspot_daily --days 7 --out ./data/tiles/kde_latest.geojson
"""
import argparse
import numpy as np
import pandas as pd
from sqlalchemy import text
from services.kde import kde_polygons
from db import engine

def fetch_recent_points(days: int) -> np.ndarray:
    sql = text("""
        SELECT ST_X(geom) AS lon, ST_Y(geom) AS lat
        FROM call_events
        WHERE ts >= NOW() - (:days || ' days')::interval
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"days": days}).mappings().all()
    if not rows:
        return np.zeros((0,2))
    df = pd.DataFrame(rows)
    return df[["lon","lat"]].to_numpy()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--bandwidth", type=float, default=1500.0)
    ap.add_argument("--grid", type=int, default=128)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    pts = fetch_recent_points(args.days)
    gj = kde_polygons(pts, args.bandwidth, args.grid)
    import json, os
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(gj, f)
    print(f"kde_geojson,{args.out}")
