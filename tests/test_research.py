import pandas as pd
import pytest

from src.forecasting import make_forecast_features, walk_forward_forecast
from src.research import build_market_panel, run_scenarios


def market_frame(rows=12):
    dates = pd.date_range("2024-01-01", periods=rows)
    return pd.DataFrame({
        "delivery_date": dates,
        "dam_weighted_mcp_inr_per_mwh": range(100, 100 + rows),
        "dam_mcp_inr_per_mwh": range(101, 101 + rows),
        "dam_mcv_mwh": [1000] * rows,
        "dam_purchase_bid_mwh": [1200] * rows,
        "dam_sell_bid_mwh": [1300] * rows,
    })


def test_forecast_features_are_lagged():
    panel = build_market_panel(market_frame())
    features = make_forecast_features(panel)
    assert pd.isna(features.loc[0, "price_lag_1d"])
    assert features.loc[2, "price_lag_1d"] == panel.loc[1, "dam_weighted_mcp_inr_per_mwh"]
    assert features.loc[8, "price_mean_7d"] == pytest.approx(panel.loc[1:7, "dam_weighted_mcp_inr_per_mwh"].mean())


def test_walk_forward_predictions_start_after_training_window():
    panel = build_market_panel(market_frame(25))
    predictions = walk_forward_forecast(panel, min_train=10)
    assert predictions["delivery_date"].min() > panel["delivery_date"].iloc[10]
    assert predictions["delivery_date"].is_unique


def test_scenario_does_not_fabricate_missing_fundamentals():
    panel = build_market_panel(market_frame())
    result = run_scenarios(panel, demand_change_pct=5)[0]
    assert result.supported is False
    assert result.result == {}