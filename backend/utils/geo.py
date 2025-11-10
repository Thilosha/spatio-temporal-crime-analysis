from typing import Tuple
import numpy as np
import geopandas as gpd
from shapely.geometry import Point, Polygon, box
from pyproj import Transformer

def reproject_gdf(gdf: gpd.GeoDataFrame, to_crs: str) -> gpd.GeoDataFrame:
    """Reproject GeoDataFrame to target CRS string like 'EPSG:3857'."""
    return gdf.to_crs(to_crs)  # GeoPandas handles transformations [web:9]

def transform_xy(xs: np.ndarray, ys: np.ndarray, src_epsg: str, dst_epsg: str) -> Tuple[np.ndarray, np.ndarray]:
    """Transform arrays of x,y between CRSs."""
    tr = Transformer.from_crs(src_epsg, dst_epsg, always_xy=True)  # [web:9]
    x2, y2 = tr.transform(xs, ys)
    return np.asarray(x2), np.asarray(y2)

def buffer_points(points: np.ndarray, radius: float) -> gpd.GeoSeries:
    """Create circular buffers around points (planar units of CRS)."""
    geoms = [Point(x, y).buffer(radius) for x, y in points]
    return gpd.GeoSeries(geoms, crs="EPSG:3857")  # common planar web CRS [web:9]

def make_grid(bounds: Tuple[float, float, float, float], cell: float) -> gpd.GeoDataFrame:
    """Create square grid polygons over bounds (xmin, ymin, xmax, ymax)."""
    xmin, ymin, xmax, ymax = bounds
    xs = np.arange(xmin, xmax, cell)
    ys = np.arange(ymin, ymax, cell)
    polys = []
    for x in xs:
        for y in ys:
            polys.append(box(x, y, x + cell, y + cell))
    return gpd.GeoDataFrame({"geometry": polys}, crs="EPSG:3857")  # [web:9]
