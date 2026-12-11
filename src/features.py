from __future__ import annotations
import pandas as pd


def add_operational_lags(frame: pd.DataFrame, columns: list[str], lag_days: int = 2) -> pd.DataFrame:
    """Create conservative lags; same-day values are never admitted."""
    if lag_days < 1:
        raise ValueError("operational lag must be at least one day")
    out = frame.sort_values("delivery_date").copy()
    for column in columns:
        out[f"{column}_lag_{lag_days}d"] = out[column].shift(lag_days)
    return out


def add_ex_post_fundamentals(frame: pd.DataFrame, demand: str, solar: str, wind: str, thermal: str | None = None) -> pd.DataFrame:
    out = frame.copy()
    out["variable_renewables_mwh"] = out[solar] + out[wind]
    out["residual_demand_mwh"] = out[demand] - out["variable_renewables_mwh"]
    out["residual_demand_change_mwh"] = out["residual_demand_mwh"].diff()
    if thermal:
        out["thermal_share"] = out[thermal] / out[demand]
    return out
