import time
import os
from functools import lru_cache
from typing import List, Tuple
import requests  # lightweight HTTP client [web:10]

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"  # public geocoder [web:10]
MAPBOX_URL = "https://api.mapbox.com/geocoding/v5/mapbox.places/{q}.json"  # Mapbox endpoint [web:10]
ARCGIS_URL = "https://geocode-api.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"  # ArcGIS [web:10]

MAPBOX_TOKEN = os.getenv("MAPBOX_TOKEN", "")
ARCGIS_TOKEN = os.getenv("ARCGIS_API_KEY", "")

HEADERS = {"User-Agent": "risk-intel-demo/1.0"}  # be polite to public APIs [web:10]

@lru_cache(maxsize=5000)
def geocode_nominatim(q: str) -> Tuple[float, float]:
    r = requests.get(NOMINATIM_URL, params={"q": q, "format": "json", "limit": 1}, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError("not found")
    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    time.sleep(1)  # courtesy delay [web:10]
    return lon, lat  # WGS84 [web:10]

@lru_cache(maxsize=5000)
def geocode_mapbox(q: str) -> Tuple[float, float]:
    if not MAPBOX_TOKEN:
        raise RuntimeError("MAPBOX_TOKEN not set")
    url = MAPBOX_URL.format(q=requests.utils.quote(q))
    r = requests.get(url, params={"access_token": MAPBOX_TOKEN, "limit": 1}, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    feats = data.get("features", [])
    if not feats:
        raise ValueError("not found")
    lon, lat = feats[0]["center"]
    return lon
