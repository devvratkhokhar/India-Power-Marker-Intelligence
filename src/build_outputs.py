from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.forecasting import regime_scores, score_forecasts, walk_forward_forecast
from src.research import TARGET, build_market_panel, identify_market_stress, market_quality_report, run_scenarios


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, default=str), encoding="utf-8")


def _report(scores: pd.DataFrame, quality: dict, stress: pd.DataFrame, predictions: pd.DataFrame, regimes: pd.DataFrame) -> str:
    best = scores.iloc[0]
    naive = scores.loc[scores["model"] == "naive_lag_1d"].iloc[0]
    stress_count = int(stress["market_stress_proxy"].sum())
    return f"""# India Power Market Intelligence: Price Formation, Renewable Integration & Short-Term DAM Price Forecasting

## 1. Executive Summary

This build is deliberately scoped to the validated IEX DAM daily market dataset. It contains {quality['rows']:,} observations from {quality['start']} through {quality['end']}. No demand, generation, renewable, weather, or NPP/CEA series is present in the repository, so this release does not claim to estimate residual demand, renewable causality, or a fundamental stress index.

The leakage-controlled expanding-window backtest contains {len(predictions):,} forecasts. The best tested model by MAE was **{best['model']}**, with MAE {best['mae']:.2f} INR/MWh and RMSE {best['rmse']:.2f} INR/MWh, compared with {naive['mae']:.2f} INR/MWh for the one-day naive benchmark. This is a market-history forecasting result, not evidence that fundamentals improve forecasts.

The observable market-stress proxy flags {stress_count:,} days ({stress_count / len(stress):.1%}) using a pre-declared high-price or MCP-spread rule. It is an outcome-oriented monitoring label and must not be described as a physical scarcity index.

## 2. India Power Market Context

The target is the IEX Day-Ahead Market weighted MCP in INR/MWh. The daily aggregation is appropriate for the available market series but cannot represent intraday dispatch, regional congestion, or technology-level renewable availability.

## 3. Research Questions

This release answers the reproducible market-only subset: how much predictive information is contained in lagged DAM prices, calendar structure, and recent market history? The demand, residual-demand, renewable-integration, and physical stress questions remain open pending matched authoritative fundamentals.

## 4. Data & Sources

IEX daily market snapshots are preserved under `data/raw/`, with retrieval manifests under `data/metadata/`. The consolidated source-quality audit reports no calendar gaps and identical overlaps removed. IEX output is a cleared market outcome; its publication timing is not treated as proof of same-delivery forecast availability.

## 5. Methodology

The operational feature set uses only prior weighted MCP values, prior seven-day price history, and calendar fields. Each forecast is generated after an expanding training window containing only earlier rows. No random split, future market volume, or same-day outcome is used as a predictor.

## 6. Price Formation

The available data can establish association between weighted MCP, ordinary MCP, cleared volume, bids, spread, and calendar periods. It cannot identify the underlying supply stack or causal effects of demand and renewable output without matching fundamentals.

## 7. Demand, Generation & Residual Demand

Not estimated in this release. NPP/CEA workbook files and a defensible historical solar/wind series are absent. The project intentionally does not interpolate or fabricate these variables.

## 8. Renewable Integration

Not estimated. Daily IEX prices alone cannot support a solar, wind, duck-curve, ramp, or cannibalisation conclusion.

## 9. Market Stress

The proxy is defined as weighted MCP at or above the historical 90th percentile, or an absolute weighted-MCP versus MCP spread at or above its 90th percentile. This identifies unusual observed market outcomes, not their physical cause.

## 10. Regime Analysis

Regime-specific forecast scores are written to `data/processed/regime_scores.csv`. They should be interpreted as conditional market-history performance and not as evidence of demand or renewable regimes.

## 11-15. Forecasting, Model Results, Error Analysis & Explainability

The full score table is in `data/processed/forecast_scores.csv`; forecasts are in `data/processed/walk_forward_forecasts.csv`. The best model is selected by backtest MAE, with RMSE, sMAPE, and directional accuracy retained. Feature importance or SHAP is not presented because the current research scope does not justify a causal interpretation of these lag/calendar variables.

## 16. Scenario Analysis

`run_scenarios` returns an explicitly unsupported result when demand, solar, and wind are absent. No price scenario is reported in this release.

## 17. Commercial Implications

The defensible commercial implication is methodological: traders and market analysts can benchmark short-term DAM expectations against recent price history, but should not treat this market-only model as a dispatch, renewable-capture, storage-arbitrage, or investment model. Thermal, renewable, and storage implications require matched fundamentals and intraday data.

## 18. Limitations

The principal limitation is data scope. All-India daily IEX outcomes do not reveal regional scarcity, bid curves, generation availability, demand, renewable output, weather, outages, or publication-time information. The apparent forecast improvement should therefore be treated as conditional and provisional.

## 19. Conclusions

The current evidence supports a clean IEX market-history benchmark and a reproducible leakage-controlled forecasting framework. It does not support the project's central residual-demand claim yet. The next research gate is authoritative NPP/CEA schema validation and a matched solar/wind source.

## 20. Appendix

Machine-readable outputs: `data/processed/market_quality_report.json`, `forecast_scores.csv`, `regime_scores.csv`, and `walk_forward_forecasts.csv`.
"""


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    processed = root / "data" / "processed"
    reports = root / "reports"
    source = pd.read_csv(processed / "iex_dam_daily_consolidated.csv", parse_dates=["delivery_date"])
    panel = build_market_panel(source)
    stressed = identify_market_stress(panel)
    quality = market_quality_report(stressed)
    predictions = walk_forward_forecast(stressed, min_train=365)
    scores = score_forecasts(predictions)
    regimes = regime_scores(predictions, stressed)
    _write_json(processed / "market_quality_report.json", quality)
    stressed.to_csv(processed / "iex_dam_market_panel.csv", index=False)
    predictions.to_csv(processed / "walk_forward_forecasts.csv", index=False)
    scores.to_csv(processed / "forecast_scores.csv", index=False)
    regimes.to_csv(processed / "regime_scores.csv", index=False)
    _write_json(processed / "scenario_capability.json", {"scenarios": [result.__dict__ for result in run_scenarios(stressed)]})
    (reports / "India_Power_Market_Intelligence_Report.md").write_text(_report(scores, quality, stressed, predictions, regimes), encoding="utf-8")


if __name__ == "__main__":
    main()