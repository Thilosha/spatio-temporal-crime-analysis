import os, json, joblib, sys

def main(dirpath):
    gbm = joblib.load(os.path.join(dirpath, "gbm_model.pkl"))
    poi = joblib.load(os.path.join(dirpath, "poisson_model.pkl"))
    with open(os.path.join(dirpath, "feature_meta.txt")) as f:
        feats = [ln.strip() for ln in f if ln.strip()]

    print("gbm_n_estimators", getattr(gbm, "n_estimators", None))
    print("poisson_params", isinstance(poi, dict) and "coef" in poi)
    print("n_features", len(feats))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "./models_store")
