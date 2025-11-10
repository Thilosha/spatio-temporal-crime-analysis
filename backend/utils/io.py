import os
from typing import Optional
import pandas as pd

def ensure_dir(path: str) -> None:
    """Create directory if it does not exist."""
    os.makedirs(path, exist_ok=True)  # [web:10]

def save_parquet(df: pd.DataFrame, path: str) -> None:
    """Write DataFrame as parquet; creates parent directories."""
    ensure_dir(os.path.dirname(path))
    df.to_parquet(path, index=False)  # [web:10]

def load_parquet(path: str) -> pd.DataFrame:
    """Read DataFrame from parquet."""
    return pd.read_parquet(path)  # [web:10]

def save_feather(df: pd.DataFrame, path: str) -> None:
    ensure_dir(os.path.dirname(path))
    df.to_feather(path)  # [web:10]

def load_feather(path: str) -> pd.DataFrame:
    return pd.read_feather(path)  # [web:10]

def atomic_write_text(text: str, path: str) -> None:
    """Atomic write via temp file rename."""
    ensure_dir(os.path.dirname(path))
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)  # [web:10]
