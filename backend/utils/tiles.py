import os
import json
from typing import Dict, Tuple
import mercantile  # web tiles helper [web:10]
from shapely.geometry import shape, mapping
from shapely.ops import transform
from functools import partial
import pyproj

def bbox_from_tile(z: int, x: int, y: int) -> Tuple[float, float, float, float]:
    """Return lon/lat WGS84 bbox for a Z/X/Y tile."""
    b = mercantile.bounds(x, y, z)
    return (b.west, b.south, b.east, b.north)  # [web:10]

def cut_geojson_to_tile(geojson: Dict, z: int, x: int, y: int) -> Dict:
    """Clip GeoJSON features to the tile bbox (lon/lat)."""
    bbox = bbox_from_tile(z, x, y)
    tile_poly = {
        "type": "Polygon",
        "coordinates": [[
            [bbox[0], bbox[1]], [bbox[2], bbox[1]],
            [bbox[2], bbox[3]], [bbox[0], bbox[3]],
            [bbox[0], bbox[1]]
        ]]
    }
    tile_geom = shape(tile_poly)
    out_feats = []
    for feat in geojson.get("features", []):
        try:
            g = shape(feat["geometry"])
            inter = g.intersection(tile_geom)
            if not inter.is_empty:
                f = dict(feat)
                f["geometry"] = mapping(inter)
                out_feats.append(f)
        except Exception:
            continue
    return {"type": "FeatureCollection", "features": out_feats}  # [web:10]

def save_geojson(obj: Dict, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f)  # [web:10]
