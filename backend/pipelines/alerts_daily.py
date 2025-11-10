"""
Daily job: build space-time cube, run simple Poisson scan, and insert alert polygon stub.
Usage:
  python -m pipelines.alerts_daily --days 14
"""
import pandas as pd
from sqlalchemy import text
from db import engine
from services.st_cube import space_time_cube
from services.cluster_scan import poisson_scan

def fetch_xy_t(days: int) -> pd.DataFrame:
    sql = text("""
        SELECT ts, ST_X(geom) AS x, ST_Y(geom) AS y
        FROM call_events
        WHERE ts >= NOW() - (:days || ' days')::interval
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"days": days}).mappings().all()
    return pd.DataFrame(rows)

def insert_alert_stub(category: str, severity: float, t0, t1):
    # For demo: insert a null-geometry multipolygon placeholder
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO alert_clusters (category, severity, window_start, window_end, geom)
            VALUES (:cat, :sev, :w0, :w1, ST_SetSRID(ST_Collect(ARRAY[]::geometry[]),4326))
        """), {"cat": category, "sev": severity, "w0": t0, "w1": t1})

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--cell_m", type=float, default=500.0)
    ap.add_argument("--freq", default="1H")
    args = ap.parse_args()

    df = fetch_xy_t(args.days)
    if df.empty:
        print("no_data")
        raise SystemExit(0)

    cube = space_time_cube(df.assign(ts=pd.to_datetime(df["ts"], utc=True)), args.cell_m, args.freq)
    scan = poisson_scan(cube)
    insert_alert_stub("emerging", scan["score"], cube["t"].min(), cube["t"].max())
    print(f"alert_score,{scan['score']}")
