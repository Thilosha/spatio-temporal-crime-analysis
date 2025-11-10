import time
from typing import List, Tuple
import requests
from flask import Blueprint, request, jsonify

geocode_bp = Blueprint("geocode", __name__, url_prefix="/geocode")

# naive in-memory cache for demo; swap for Redis in prod [web:10]
_GEOCACHE = {}

def nominatim_geocode(addr: str) -> Tuple[float, float]:
    """
    Simple Nominatim call with courtesy delay. For production, add key, retries, and backoff. [web:10]
    """
    if addr in _GEOCACHE:
        return _GEOCACHE[addr]
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": addr, "format": "json", "limit": 1}
    r = requests.get(url, params=params, headers={"User-Agent": "risk-intel-demo"})
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError("not found")
    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    _GEOCACHE[addr] = (lon, lat)
    time.sleep(1)  # rate-limit courtesy [web:10]
    return lon, lat

@geocode_bp.post("/batch")
def geocode_batch():
    """
    Body: {"addresses": ["...", "..."]} -> [{"address": "...", "lon": ..., "lat": ...}, ...] [web:10]
    """
    payload = request.get_json(force=True, silent=False)
    addresses: List[str] = payload.get("addresses", [])
    out = []
    for a in addresses:
        try:
            lon, lat = nominatim_geocode(a)
            out.append({"address": a, "lon": lon, "lat": lat})
        except Exception as e:
            out.append({"address": a, "error": str(e)})
    return jsonify({"results": out})
# [web:10]
