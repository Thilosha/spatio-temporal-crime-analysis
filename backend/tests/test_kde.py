import numpy as np
from services.kde import kde_polygons

def test_kde_empty():
    gj = kde_polygons(np.zeros((0,2)))
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) == 0

def test_kde_basic():
    pts = np.array([[-71.06, 42.36], [-71.05, 42.37], [-71.07, 42.35]])
    gj = kde_polygons(pts, bandwidth=0.01, grid=16)
    assert gj["type"] == "FeatureCollection"
    assert isinstance(gj["features"], list)
