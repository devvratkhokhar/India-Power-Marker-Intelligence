from __future__ import annotations
import numpy as np
import pandas as pd


def mae(actual: pd.Series, predicted: pd.Series) -> float:
    return float(np.mean(np.abs(actual.to_numpy() - predicted.to_numpy())))


def rmse(actual: pd.Series, predicted: pd.Series) -> float:
    return float(np.sqrt(np.mean((actual.to_numpy() - predicted.to_numpy()) ** 2)))


def baseline_forecasts(frame: pd.DataFrame, target: str) -> pd.DataFrame:
    out = frame[["delivery_date", target]].copy()
    out["naive_lag_1d"] = out[target].shift(1)
    out["seasonal_lag_7d"] = out[target].shift(7)
    out["rolling_mean_7d"] = out[target].shift(1).rolling(7).mean()
    return out


def score_baselines(predictions: pd.DataFrame, target: str) -> pd.DataFrame:
    scores = []
    for model in predictions.columns.drop(["delivery_date", target]):
        valid = predictions[[target, model]].dropna()
        scores.append({"model": model, "n": len(valid), "mae": mae(valid[target], valid[model]), "rmse": rmse(valid[target], valid[model])})
    return pd.DataFrame(scores).sort_values("mae")
