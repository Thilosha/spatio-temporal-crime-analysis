"""
Train GBM and Poisson GLM on tract-hourly features and persist artifacts.
Usage:
  python -m pipelines.train_models --features ./data/features/tract_hourly.parquet --outdir ./models_store
"""
import os
import argparse
import joblib
import pandas as pd
import numpy as np
from xgboost import XGBRegressor
import statsmodels.api as sm

def split_xy(df: pd.DataFrame):
    y = df["y"].astype(float)
    X = df.drop(columns=["y"])
    # One-hot encode tract and categorical seasonal fields if present
    cat_cols = [c for c in X.columns if X[c].dtype == "object" or str(X[c].dtype).startswith("category")]
    if cat_cols:
        X = pd.get_dummies(X, columns=cat_cols, drop_first=True)
    X = X.fillna(0.0)
    return X, y

def train_gbm(X, y):
    model = XGBRegressor(
        n_estimators=500, max_depth=6, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, objective="reg:squarederror", reg_lambda=1.0
    )
    model.fit(X, y)
    return model

def train_poisson(X, y):
    Xc = sm.add_constant(X)
    model = sm.GLM(y, Xc, family=sm.families.Poisson()).fit()
    return model

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    df = pd.read_parquet(args.features)
    X, y = split_xy(df)

    gbm = train_gbm(X, y)
    poi = train_poisson(X, y)

    joblib.dump(gbm, os.path.join(args.outdir, "gbm_model.pkl"))
    joblib.dump({"params": list(X.columns), "coef": getattr(poi, "params", None)}, os.path.join(args.outdir, "poisson_model.pkl"))
    with open(os.path.join(args.outdir, "feature_meta.txt"), "w") as f:
        f.write("\n".join(X.columns))
    print("models_trained,2")
