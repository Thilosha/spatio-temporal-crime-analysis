import numpy as np
from typing import Dict, List
from shapely.geometry import Polygon, MultiPolygon, Point, MultiPoint
from shapely.geometry import mapping
from sklearn.neighbors import KernelDensity  # KDE core [web:7]

def kde_polygons(points_xy: np.ndarray, bandwidth: float = 1500.0, grid: int = 128) -> Dict:
    if points_xy.size == 0:
        return {"type": "FeatureCollection", "features": []}
    kde = KernelDensity(bandwidth=bandwidth, kernel="gaussian").fit(points_xy)  # [web:7]
    xmin, ymin = points_xy.min(axis=0)
    xmax, ymax = points_xy.max(axis=0)
    xv = np.linspace(xmin, xmax, grid)
    yv = np.linspace(ymin, ymax, grid)
    gx, gy = np.meshgrid(xv, yv)
    sample = np.vstack([gx.ravel(), gy.ravel()]).T
    z = np.exp(kde.score_samples(sample)).reshape(grid, grid)  # density [web:7]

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
        hull = MultiPoint([Point(x, y) for x, y in points_xy]).convex_hull
        return {"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": mapping(hull), "properties": {"level": 1.0}}]}
