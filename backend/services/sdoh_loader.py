import pandas as pd

def load_sdoh_tract(path: str) -> pd.DataFrame:
    """
    Load tract-level SDoH CSV/Parquet with columns:
    tract, median_income, housing_instability, transit_access, green_space_pct, population. [web:13]
    """
    if path.endswith(".parquet"):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)
    needed = ["tract", "median_income", "housing_instability", "transit_access", "green_space_pct", "population"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df[needed]  # normalized features by tract [web:13]

def load_sdoh_bg(path: str) -> pd.DataFrame:
    needed = ["bg", "median_income", "housing_instability", "transit_access", "green_space_pct", "population"]
    if path.endswith(".parquet"):
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df[needed]  # normalized features by BG [web:13]
