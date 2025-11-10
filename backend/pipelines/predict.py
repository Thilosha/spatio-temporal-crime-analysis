"""
Batch predict next 168 hours for each tract using trained models.
Usage:
  python -m pipelines.predict --features ./data/features/tract_hourly.parquet --models ./models_store --out parquet --table forecast_tract_hourly
"""
import os
import argparse
import joblib
import pandas as pd
from sqlalchemy import text
from db import engine

def load_models(models_dir: str):
    gbm = joblib.load(os.path.join(models_dir, "gbm_model.pkl"))
    poi = joblib.load(os.path.join(models_dir, "poisson_model.pkl"))
    with open(os.path.join(models_dir, "feature_meta.txt")) as f:
        feature_names = [ln.strip() for ln in f if ln.strip()]
    return gbm, poi, feature_names

def build_future(df: pd.DataFrame) -> pd.DataFrame:
    tmax = pd.to_datetime(df["t"]).max()
    horizon = pd.date_range(tmax, periods=168, freq="H", inclusive="right")
    tracts = df["tract"].unique()
    fut = []
    for tr in tracts:
        for ts in horizon:
            fut.append({"tract": tr, "t": ts})
    return pd.DataFrame(fut)

def align_features(df: pd.DataFrame, feature_names):
    # Recreate seasonality and lags as needed; for demo, fill zeros and align columns
    X = pd.DataFrame(0.0, index=df.index, columns=feature_names)
    return X

def write_forecasts(preds: pd.DataFrame, table: str):
    with engine.begin() as conn:
        # Bulk insert using text for simplicity
        for _, r in preds.iterrows():
            conn.execute(text("""
                INSERT INTO forecast_tract_hourly (tract, t, model, yhat, horizon_h, version)
                VALUES (:tract, :t, :model, :yhat, :h, :v)
            """), {
                "tract": r["tract"], "t": r["t"].to_pydatetime(),
                "model": r["model"], "yhat": float(r["yhat"]),
                "h": int(r["horizon_h"]), "v": "v0"
            })

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--out", choices=["db","parquet","csv"], default="db")
    ap.add_argument("--table", default="forecast_tract_hourly")
    ap.add_argument("--outfile", default="./data/features/forecast.parquet")
    args = ap.parse_args()

    hist = pd.read_parquet(args.features)
    gbm, poi, feats = load_models(args.models)
    fut = build_future(hist)
    Xf = align_features(fut, feats)
    gbm_pred = gbm.predict(Xf)
    preds = fut.copy()
    preds["yhat"] = gbm_pred
    preds["model"] = "gbm"
    preds["horizon_h"] = 1  # placeholder

    if args.out == "db":
        write_forecasts(preds, args.table)
        print(f"forecasts_written,{len(preds)}")
    elif args.out == "parquet":
        preds.to_parquet(args.outfile, index=False)
        print(f"forecasts_file,{args.outfile}")
    else:
        preds.to_csv(args.outfile, index=False)
        print(f"forecasts_file,{args.outfile}")
