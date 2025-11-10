import numpy as np
import pandas as pd

def poisson_scan(cube: pd.DataFrame, baseline_rate: float = None, max_cells: int = 50):
    """
    Simple, fast Poisson scan over space-time cells (likelihood ratio). [web:19]
    cube: columns gx, gy, t, count.
    baseline_rate: if None, use global mean.
    Returns top cluster summary (indices and score).
    """
    if cube.empty:
        return {"score": 0.0, "cells": [], "t_window": []}

    lam = baseline_rate if baseline_rate is not None else cube["count"].mean()
    # Score per cell ~ (count * log(count/lam) - (count - lam)) with safeguards [web:19]
    counts = cube["count"].values.astype(float)
    eps = 1e-9
    score_cells = counts * np.log((counts + eps) / (lam + eps)) - (counts - lam)
    # Pick top cells (very naive; replace with windowed neighborhoods in prod) [web:19]
    top_idx = np.argsort(score_cells)[-max_cells:]
    sel = cube.iloc[top_idx]
    score = float(score_cells[top_idx].sum())
    return {
        "score": score,
        "cells": sel[["gx", "gy"]].drop_duplicates().to_dict(orient="records"),
        "t_window": [sel["t"].min().isoformat(), sel["t"].max().isoformat()]
    }
