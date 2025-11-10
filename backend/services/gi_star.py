import numpy as np

def gi_star(counts: np.ndarray, w: np.ndarray) -> np.ndarray:
    """
    Local Getis-Ord Gi* statistic with row-standardized weights. [web:2]
    counts: vector of values per cell.
    w: weight matrix (n x n), zeros on diagonal.
    Returns z-scores per cell.
    """
    x = counts.astype(float)
    n = len(x)
    xbar = x.mean()
    s = x.std(ddof=1)
    if s == 0:
        return np.zeros_like(x)
    # Row-standardize weights so sums = 1 (excluding self) [web:2]
    ws = w / (w.sum(axis=1, keepdims=True) + 1e-12)
    sum_wxi = ws.dot(x)
    sum_w = ws.sum(axis=1)
    num = sum_wxi - xbar * sum_w
    den = s * np.sqrt(((sum_w * (n - sum_w)) / (n - 1 + 1e-12)))
    z = np.divide(num, den, out=np.zeros_like(num), where=den != 0)
    return z  # positive = hot, negative = cold [web:2]
