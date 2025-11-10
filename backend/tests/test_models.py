import os
import pandas as pd
from pipelines.train_models import split_xy, train_gbm, train_poisson

def test_training():
    # synthetic small dataset
    df = pd.DataFrame({
        "y": [0,1,2,3,4,5,6,7,8,9],
        "tract": ["T1"]*10,
        "hour_of_week": list(range(10)),
        "is_holiday": [False]*10,
        "lag_1": list(range(10)),
        "lag_24": [0]*10,
        "lag_168": [0]*10
    })
    X, y = split_xy(df)
    gbm = train_gbm(X, y)
    poi = train_poisson(X, y)
    assert hasattr(gbm, "predict")
    assert hasattr(poi, "predict")
