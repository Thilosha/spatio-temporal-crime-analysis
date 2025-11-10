import io
import json
import os
from datetime import datetime
from typing import List

import numpy as np
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS
from shapely.geometry import Point, Polygon, MultiPolygon, mapping

from config import config
from db import db_ok

# Optional: lightweight KDE without geopandas dependency at runtime
from sklearn.neighbors import KernelDensity  # [web:7]

app = Flask(__name__)
app.config.from_object(config)  # [web:10]
CORS(app)  # [web:10]

# ------------- Utilities ------------- #

def parse_calls_csv(file_storage) -> pd.DataFrame:
    """
    Expect columns: timestamp,address,lon,lat,call_type,source.
    If lon/lat missing, this sample does NOT geocode (stub).  # [web:10][web:12]
    """
    content = file_storage.read()
    df = pd.read_csv(io.BytesIO(content))
    if "timestamp" not in df.columns:
        raise ValueError("timestamp column required")
    df["ts"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    if "lon" not in df.columns or "lat" not in df.columns:
        # In a full system, call geocoder + cache here.  # [web:10]
        raise ValueError("lon/lat columns required in this minimal runnable stub")
    df = df.dropna(subset=["ts", "lon", "lat"])
    df["hour_of_week"] = df["ts"].dt.dayofweek * 24 + df["ts"].dt.hour  # [web:10]
    return df[["ts", "lon", "lat", "call_type", "source", "hour_of_week"]]


def kde_polygons(df: pd.DataFrame, bandwidth: float = 1500.0, grid: int = 128):
    """
    Compute 2D KDE in projected meters; this stub assumes coordinates already projected.
    For runnable demo, we treat lon/lat as planar just to return a shape.  # [web:7]
    """
    if df.empty:
        return {"type": "FeatureCollection", "features": []}

    X = df[["lon", "lat"]].to_numpy()
    kde = KernelDensity(bandwidth=bandwidth, kernel="gaussian").fit(X)  # [web:7]

    xmin, ymin = X.min(axis=0)
    xmax, ymax = X.max(axis=0)
    xx = np.linspace(xmin, xmax, grid)
    yy = np.linspace(ymin, ymax, grid)
    xv, yv = np.meshgrid(xx, yy)
    sample = np.vstack([xv.ravel(), yv.ravel()]).T
    z = np.exp(kde.score_samples(sample)).reshape(grid, grid)  # [web:7]

    # Simple thresholds at quantiles to form polygon hulls (very rough).  # [web:7]
    levels = np.quantile(z, [0.80, 0.90, 0.97])
    features = []
    try:
        import matplotlib.pyplot as plt  # only for contour tracing
        cs = plt.contour(xv, yv, z, levels=levels)
        for coll, lvl in zip(cs.collections, levels):
            paths = coll.get_paths()
            all_polys: List[Polygon] = []
            for p in paths:
                v = p.vertices
                poly = Polygon(v)
                if poly.is_valid and not poly.is_empty:
                    all_polys.append(poly)
            if all_polys:
                geom = MultiPolygon(all_polys) if len(all_polys) > 1 else all_polys[0]
                features.append({
                    "type": "Feature",
                    "geometry": mapping(geom),
                    "properties": {"level": float(lvl)}
                })
        plt.close()
    except Exception:
        # Fallback: convex hull of all points
        from shapely.geometry import MultiPoint
        hull = MultiPoint([Point(x, y) for x, y in X]).convex_hull
        features.append({
            "type": "Feature",
            "geometry": mapping(hull),
            "properties": {"level": float(levels[-1])}
        })

    return {"type": "FeatureCollection", "features": features}


def dummy_forecast(df: pd.DataFrame):
    """
    Stub: returns 168-hour naive forecast per pseudo-tract label.  # [web:15]
    In real system, join to tract BG and run GBM/Poisson ensemble.  # [web:8][web:15]
    """
    if df.empty:
        return []

    # Simple bucketing: assign each row to a fake "tract" by grid hash
    bins_lon = pd.cut(df["lon"], 5, labels=[f"T{i}" for i in range(5)])
    horizon = pd.date_range(datetime.utcnow(), periods=168, freq="H")
    out = []
    for tract in bins_lon.unique():
        base = max(1, int((bins_lon == tract).sum()))
        for ts in horizon:
            out.append({
                "tract": str(tract),
                "t": ts.isoformat(),
                "gbm": float(base * 0.8),   # placeholder [web:15]
                "poisson": float(base * 0.6)  # placeholder [web:15]
            })
    return out


def emerging_hotspots_stub(df: pd.DataFrame):
    """
    Simple 'emerging' classification by recent call uptick.  # [web:2]
    Returns empty GeoJSON with categories in properties for demo.
    """
    return {"type": "FeatureCollection", "features": []}


# In-memory store for demo (replace with DB usage)
CALLS_CACHE = pd.DataFrame(columns=["ts", "lon", "lat", "call_type", "source", "hour_of_week"])

# ------------- Routes ------------- #

@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "db": db_ok(),
        "env": config.ENV
    })
# [web:10]

@app.post("/ingest/calls")
def ingest_calls():
    """
    Accept file upload with calls CSV; appends to in-memory store for demo.
    For production, push into PostGIS and kick ETL jobs.  # [web:10][web:12]
    """
    if "file" not in request.files:
        return jsonify({"error": "missing file"}), 400
    f = request.files["file"]
    try:
        df = parse_calls_csv(f)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    global CALLS_CACHE
    CALLS_CACHE = pd.concat([CALLS_CACHE, df], ignore_index=True)
    return jsonify({"rows_ingested": int(len(df)), "total_rows": int(len(CALLS_CACHE))})
# [web:10][web:12]

@app.get("/hotspots/kde")
def hotspots_kde():
    """
    Return KDE polygons as GeoJSON from current calls cache.  # [web:7]
    """
    bw = float(request.args.get("bandwidth", "0")) or 1500.0
    grid = int(request.args.get("grid", "128"))
    gj = kde_polygons(CALLS_CACHE, bandwidth=bw, grid=grid)
    return jsonify(gj)
# [web:7]

@app.get("/hotspots/emerging")
def hotspots_emerging():
    """
    Return emerging hotspot categories (stub).  # [web:2]
    """
    return jsonify(emerging_hotspots_stub(CALLS_CACHE))
# [web:2]

@app.get("/forecast/tract")
def forecast_tract():
    """
    Return 168-hour forecast per pseudo-tract (stub).  # [web:15]
    """
    preds = dummy_forecast(CALLS_CACHE)
    return jsonify({"predictions": preds})
# [web:15]

@app.get("/alerts")
def alerts():
    """
    Return active alerts (stub).  # [web:2]
    """
    return jsonify({"alerts": []})
# [web:2]

if __name__ == "__main__":
    # Run: export FLASK_ENV=development; python app.py  # [web:10]
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=config.DEBUG)
