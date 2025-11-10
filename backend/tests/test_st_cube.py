import pandas as pd
from services.st_cube import space_time_cube, mann_kendall

def test_cube_agg():
    df = pd.DataFrame({
        "ts": pd.date_range("2025-01-01", periods=4, freq="H"),
        "x": [0, 10, 0, 10],
        "y": [0, 10, 0, 10],
    })
    cube = space_time_cube(df, cell_m=10, time_freq="1H")
    assert {"gx","gy","t","count"}.issubset(set(cube.columns))
    assert cube["count"].sum() == 4

def test_mk_trend():
    s = pd.Series([1,2,3,4,5])
    z = mann_kendall(s)
    assert z > 0
