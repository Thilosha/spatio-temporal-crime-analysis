from typing import Iterable, Tuple, List
import numpy as np
import pandas as pd
try:
    import h3  # Uber H3 indexing [web:9]
except Exception:
    h3 = None

def to_h3(points_lonlat: Iterable[Tuple[float, float]], res: int = 8) -> List[str]:
    if h3 is None:
        # fallback: simple rounding buckets [web:9]
        return [f"{round(lon,3)}_{round(lat,3)}" if lon is not None and lat is not None else None for lon, lat in points_lonlat]
    return [h3.geo_to_h3(lat, lon, res) if lon is not None and lat is not None else None for lon, lat in points_lonlat]  # [web:9]

def grid_hash_xy(xs: np.ndarray, ys: np.ndarray, cell: float) -> Tuple[np.ndarray, np.ndarray]:
    gx = np.floor(xs / cell).astype(int)
    gy = np.floor(ys / cell).astype(int)
    return gx, gy  # simple planar grid for space-time cube bins [web:9]

def sjoin_bbox(df_points: pd.DataFrame, df_polys: pd.DataFrame):
    # Placeholder for spatial join if no GeoPandas; rely on DB in production [web:10]
    raise NotImplementedError("Use PostGIS ST_Intersects or GeoPandas sjoin in pipelines")
