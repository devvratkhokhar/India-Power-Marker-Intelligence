from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.research import TARGET


FEATURES = ["price_lag_1d", "price_lag_7d", "price_mean_7d", "weekday", "is_weekend", "month"]


def make_forecast_features(panel: pd.DataFrame) -> pd.DataFrame:
    out = panel[["delivery_date", TARGET, "weekday", "is_weekend", "month"]].copy()
    out["price_lag_1d"] = out[TARGET].shift(1)
    out["price_lag_7d"] = out[TARGET].shift(7)
    out["price_mean_7d"] = out[TARGET].shift(1).rolling(7, min_periods=7).mean()
    return out


def _metrics(actual: pd.Series, predicted: pd.Series) -> dict:
    error = actual.to_numpy() - predicted.to_numpy()
    denominator = (np.abs(actual.to_numpy()) + np.abs(predicted.to_numpy())) / 2
    smape = np.mean(np.divide(np.abs(error), denominator, out=np.zeros_like(error), where=denominator != 0)) * 100
    return {
        "n": int(len(actual)),
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error ** 2))),
        "smape_pct": float(smape),
        "directional_accuracy_pct": float(np.mean(np.sign(actual.diff().fillna(0).to_numpy()) == np.sign(predicted.diff().fillna(0).to_numpy())) * 100),
    }


def walk_forward_forecast(panel: pd.DataFrame, min_train: int = 365) -> pd.DataFrame:
    """Generate expanding-window predictions using only observations before each date."""
    features = make_forecast_features(panel).dropna(subset=FEATURES + [TARGET]).reset_index(drop=True)
    if len(features) <= min_train:
        raise ValueError("not enough observations for the requested training window")
    rows = []
    for index in range(min_train, len(features)):
        train = features.iloc[:index]
        test = features.iloc[[index]]
        x_train, y_train = train[FEATURES], train[TARGET]
        x_test = test[FEATURES]
        models = {
            "naive_lag_1d": None,
            "seasonal_lag_7d": None,
            "rolling_mean_7d": None,
            "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
            "gradient_boosting": GradientBoostingRegressor(random_state=42, n_estimators=20, max_depth=1, learning_rate=0.05, loss="huber"),
        }
        predictions = {
            "naive_lag_1d": float(test["price_lag_1d"].iloc[0]),
            "seasonal_lag_7d": float(test["price_lag_7d"].iloc[0]),
            "rolling_mean_7d": float(test["price_mean_7d"].iloc[0]),
        }
        for name in ["ridge", "gradient_boosting"]:
            models[name].fit(x_train, y_train)
            predictions[name] = float(models[name].predict(x_test)[0])
        rows.append({"delivery_date": test["delivery_date"].iloc[0], "actual": float(test[TARGET].iloc[0]), **predictions})
    return pd.DataFrame(rows)


def score_forecasts(predictions: pd.DataFrame) -> pd.DataFrame:
    scores = []
    for model in predictions.columns.drop(["delivery_date", "actual"]):
        metrics = _metrics(predictions["actual"], predictions[model])
        scores.append({"model": model, **metrics})
    return pd.DataFrame(scores).sort_values("mae").reset_index(drop=True)


def regime_scores(predictions: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    context = panel[["delivery_date", "price_percentile", "market_stress_proxy"]]
    joined = predictions.merge(context, on="delivery_date", how="left")
    groups = {
        "high_price": joined["price_percentile"] >= 0.9,
        "low_price": joined["price_percentile"] <= 0.1,
        "stress_proxy": joined["market_stress_proxy"] == 1,
        "normal": joined["market_stress_proxy"] == 0,
    }
    rows = []
    for regime, mask in groups.items():
        for model in predictions.columns.drop(["delivery_date", "actual"]):
            subset = joined.loc[mask, ["actual", model]].dropna()
            if len(subset):
                rows.append({"regime": regime, "model": model, **_metrics(subset["actual"], subset[model])})
    return pd.DataFrame(rows)