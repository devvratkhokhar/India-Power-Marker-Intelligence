from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


TARGET = "dam_weighted_mcp_inr_per_mwh"


def build_market_panel(frame: pd.DataFrame) -> pd.DataFrame:
    """Create leakage-neutral calendar and market-shape fields from IEX data."""
    required = {"delivery_date", TARGET, "dam_mcp_inr_per_mwh", "dam_mcv_mwh"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"missing market columns: {sorted(missing)}")
    panel = frame.copy()
    panel["delivery_date"] = pd.to_datetime(panel["delivery_date"], errors="raise")
    if panel["delivery_date"].duplicated().any():
        raise ValueError("market panel contains duplicate delivery dates")
    panel = panel.sort_values("delivery_date").reset_index(drop=True)
    panel["price_spread_inr_per_mwh"] = panel[TARGET] - panel["dam_mcp_inr_per_mwh"]
    panel["price_change_inr_per_mwh"] = panel[TARGET].diff()
    panel["price_volatility_7d"] = panel[TARGET].shift(1).rolling(7, min_periods=4).std()
    panel["mcv_change_pct"] = panel["dam_mcv_mwh"].pct_change() * 100
    panel["bid_sell_ratio"] = panel["dam_sell_bid_mwh"] / panel["dam_purchase_bid_mwh"]
    panel["weekday"] = panel["delivery_date"].dt.dayofweek
    panel["is_weekend"] = panel["weekday"].isin([5, 6]).astype(int)
    panel["month"] = panel["delivery_date"].dt.month
    panel["year"] = panel["delivery_date"].dt.year
    panel["price_percentile"] = panel[TARGET].rank(pct=True)
    return panel


def market_quality_report(panel: pd.DataFrame) -> dict:
    """Return machine-readable checks for the IEX-only research panel."""
    numeric = panel.select_dtypes(include="number")
    return {
        "rows": int(len(panel)),
        "columns": list(panel.columns),
        "start": panel["delivery_date"].min().date().isoformat(),
        "end": panel["delivery_date"].max().date().isoformat(),
        "missing_values": {key: int(value) for key, value in panel.isna().sum().items() if value},
        "duplicate_dates": int(panel["delivery_date"].duplicated().sum()),
        "negative_numeric_values": {key: int((values < 0).sum()) for key, values in numeric.items()},
        "price_summary": panel[TARGET].describe(percentiles=[.1, .5, .9]).round(2).to_dict(),
    }


def identify_market_stress(panel: pd.DataFrame, percentile: float = 0.9) -> pd.DataFrame:
    """Label observable price/volume stress without calling it a fundamental stress index."""
    if not 0.5 < percentile < 1:
        raise ValueError("percentile must be between 0.5 and 1")
    out = panel.copy()
    price_cutoff = out[TARGET].quantile(percentile)
    spread_cutoff = out["price_spread_inr_per_mwh"].abs().quantile(percentile)
    out["high_price_event"] = (out[TARGET] >= price_cutoff).astype(int)
    out["wide_mcp_spread_event"] = (out["price_spread_inr_per_mwh"].abs() >= spread_cutoff).astype(int)
    out["market_stress_proxy"] = ((out["high_price_event"] == 1) | (out["wide_mcp_spread_event"] == 1)).astype(int)
    out.attrs["stress_definition"] = (
        f"price >= {percentile:.0%} historical weighted MCP or absolute weighted-MCP/MCP spread "
        f">= {percentile:.0%} historical spread; not a fundamental stress index"
    )
    return out


@dataclass(frozen=True)
class ScenarioResult:
    name: str
    supported: bool
    assumptions: dict
    result: dict
    limitation: str


def run_scenarios(panel: pd.DataFrame, demand_change_pct: float = 0, renewable_change_pct: float = 0) -> list[ScenarioResult]:
    """Run transparent fundamental scenarios only when matching fundamentals exist."""
    has_fundamentals = {"demand_mwh", "solar_mwh", "wind_mwh"}.issubset(panel.columns)
    assumptions = {"demand_change_pct": demand_change_pct, "renewable_change_pct": renewable_change_pct}
    if not has_fundamentals:
        return [ScenarioResult(
            "fundamental_scenario", False, assumptions, {},
            "No matched demand, solar, and wind series are available; no price impact is fabricated.",
        )]
    baseline = panel["demand_mwh"] - panel["solar_mwh"] - panel["wind_mwh"]
    scenario = panel["demand_mwh"] * (1 + demand_change_pct / 100) - (panel["solar_mwh"] + panel["wind_mwh"]) * (1 + renewable_change_pct / 100)
    return [ScenarioResult(
        "fundamental_scenario", True, assumptions,
        {"baseline_residual_demand_mean_mwh": float(baseline.mean()), "scenario_residual_demand_mean_mwh": float(scenario.mean()), "change_mean_mwh": float((scenario - baseline).mean())},
        "Scenario output is a sensitivity of residual demand, not a price forecast.",
    )]