import pandas as pd
from src.features import add_operational_lags, add_ex_post_fundamentals


def test_operational_lag_cannot_use_same_day_price():
    frame = pd.DataFrame({"delivery_date": pd.date_range("2024-01-01", periods=4), "price": [1, 2, 3, 4]})
    result = add_operational_lags(frame, ["price"], lag_days=2)
    assert result.loc[2, "price_lag_2d"] == 1
    assert result.loc[2, "price_lag_2d"] != result.loc[2, "price"]


def test_residual_demand_definition():
    frame = pd.DataFrame({"demand": [100], "solar": [20], "wind": [15]})
    assert add_ex_post_fundamentals(frame, "demand", "solar", "wind").loc[0, "residual_demand_mwh"] == 65
