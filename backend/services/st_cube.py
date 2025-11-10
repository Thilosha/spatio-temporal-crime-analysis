import numpy as np
import pandas as pd

def space_time_cube(df: pd.DataFrame, cell_m: float, time_freq: str):
    """
    Aggregate points to a space-time cube: grid(x,y, t) -> counts. [web:2]
    df: columns ts (datetime), x, y in projected units.
    """
    tmp = df.copy()
    tmp["t"] = tmp["ts"].dt.to_period(time_freq).dt.start_time
    tmp["gx"] = np.floor(tmp["x"] / cell_m).astype(int)
    tmp["gy"] = np.floor(tmp["y"] / cell_m).astype(int)
    cube = tmp.groupby(["gx", "gy", "t"]).size().rename("count").reset_index()
    return cube  # for trend analysis and emerging hotspots [web:2]

def mann_kendall(series: pd.Series) -> float:
    """
    Mann–Kendall trend test z-score for a time series. [web:2]
    """
    n = len(series)
    s = 0
    for i in range(n - 1):
        for j in range(i + 1, n):
            s += np.sign(series.iloc[j] - series.iloc[i])
    var_s = (n * (n - 1) * (2 * n + 5)) / 18.0
    if var_s == 0:
        return 0.0
    z = (s - 1) / np.sqrt(var_s) if s > 0 else (s + 1) / np.sqrt(var_s) if s < 0 else 0.0
    return float(z)  # positive = upward trend [web:2]
