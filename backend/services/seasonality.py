import pandas as pd
import numpy as np

def add_hour_of_week(df: pd.DataFrame, ts_col: str = "ts") -> pd.DataFrame:
    out = df.copy()
    out["hour_of_week"] = out[ts_col].dt.dayofweek * 24 + out[ts_col].dt.hour  # 0..167 [web:15]
    return out  # for short-term periodicity [web:15]

def add_holidays(df: pd.DataFrame, ts_col: str = "ts", country: str = "US") -> pd.DataFrame:
    try:
        import holidays  # national holidays library [web:15]
    except Exception:
        return df.assign(is_holiday=False)
    hol = holidays.country_holidays(country)
    out = df.copy()
    out["date"] = out[ts_col].dt.date
    out["is_holiday"] = out["date"].apply(lambda d: d in hol)
    return out.drop(columns=["date"])  # holiday flag [web:15]

def add_lags(df: pd.DataFrame, group_cols, ts_col: str, y_col: str, lags=(1, 24, 168)):
    out = df.sort_values([*group_cols, ts_col]).copy()
    for L in lags:
        out[f"lag_{L}"] = out.groupby(group_cols)[y_col].shift(L)
    out = out.fillna(0.0)
    return out  # basic autoregressive features [web:15]
