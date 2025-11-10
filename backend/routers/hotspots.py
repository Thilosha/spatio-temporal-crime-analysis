import numpy as np
import pandas as pd
from flask import Blueprint, request, jsonify
from sqlalchemy import text
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.geometry import MultiPoint
from shapely.geometry.base import BaseGeometry
from shapely.geometry import mapping
from sklearn.neighbors import KernelDensity  # KDE backbone [web:7]
from db import engine

hotspots_bp = Blueprint("hotspots", __name__, url_prefix="/hotspots")

def fetch_points(limit: int = 20000) -> pd.DataFrame:
    sql = text("""
        SELECT ST_X(geom) AS lon, ST_Y(geom) AS lat
        FROM call_events
        WHERE geom IS NOT NULL
        ORDER BY ts DESC
        LIMIT :limit
    """)
    with engine.begin() as conn:
        rows = conn.execute(sql, {"limit": limit}).mappings().all()
    if not rows:
        return pd.DataFrame(columns=["lon", "lat"])
    return pd.DataFrame(rows)  # [web:10]

def kde_geojson(points: pd.DataFrame, bandwidth: float, grid: int):
    if points.empty:
        return {"type": "FeatureCollection", "features": []}
    X = points[["lon", "lat"]].to_numpy()
    kde = KernelDensity(bandwidth=bandwidth, kernel="gaussian").fit(X)  # [web:7]
    xmin, ymin = X.min(axis=0)
    xmax, ymax = X.max(axis=0)
    xv = np.linspace(xmin, xmax, grid)
    yv = np.linspace(ymin, ymax, grid)
    gx, gy = np.meshgrid(xv, yv)
    sample = np.vstack([gx.ravel(), gy.ravel()]).T
    z = np.exp(kde.score_samples(sample)).reshape(grid, grid)  # [web:7]

    try:
        import matplotlib.pyplot as plt
        levels = np.quantile(z, [0.80, 0.90, 0.97])
        cs = plt.contour(gx, gy, z, levels=levels)
        features = []
        for coll, lvl in zip(cs.collections, levels):
            polys = []
            for p in coll.get_paths():
                v = p.vertices
                poly = Polygon(v)
                if poly.is_valid and not poly.is_empty:
                    polys.append(poly)
            if polys:
                geom = MultiPolygon(polys) if len(polys) > 1 else polys[0]
                features.append({"type": "Feature", "geometry": mapping(geom), "properties": {"level": float(lvl)}})
        plt.close()
        return {"type": "FeatureCollection", "features": features}
    except Exception:
        hull = MultiPoint([Point(x, y) for x, y in X]).convex_hull
        return {"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": mapping(hull), "properties": {"level": 1.0}}]}
    # [web:7]

@hotspots_bp.get("/kde")
def kde_endpoint():
    bw = float(request.args.get("bandwidth", "1500"))
    grid = int(request.args.get("grid", "128"))
    points = fetch_points()
    return jsonify(kde_geojson(points, bw, grid))
# [web:7][web:10]

@hotspots_bp.get("/emerging")
def emerging_endpoint():
    """
    Placeholder: classify bins based on recent uptick; returns empty for now. [web:2]
    """
    return jsonify({"type": "FeatureCollection", "features": []})
# [web:2]
