# Model Card

## Target

Daily IEX DAM weighted MCP (`dam_weighted_mcp_inr_per_mwh`), INR/MWh.

## Forecast horizon and sample

One delivery day ahead using the consolidated IEX daily sample from 2022-04-01 through 2026-09-13. The expanding-window evaluation begins after 365 training observations and produces 1,255 forecasts.

## Features

Prior-day price, prior-seven-day price, prior seven-day mean price, weekday, weekend flag, and month. All market-history fields are lagged before the delivery date.

## Excluded features

Same-day price, same-day bids/volumes, realised demand, generation, renewable output, weather, future market outcomes, and any unverified NPP/CEA field.

## Training and validation

At each forecast date, models are fitted on all earlier eligible observations. There is no random split. Models are compared with one-day, seven-day, and seven-day rolling-mean benchmarks, Ridge regression, and gradient boosting.

## Current metrics

See `data/processed/forecast_scores.csv`. Metrics include MAE, RMSE, sMAPE, and directional accuracy. Results are conditional on the market-only feature set and sample.

## Leakage controls

Features are constructed with `shift(1)` or `shift(7)`. Forecast rows are generated only after the minimum historical window. Cleared same-day market outcomes are not predictors.

## Failure cases and limitations

The model cannot explain physical causes of price stress, regional congestion, outages, demand shocks, renewable availability, or bid-stack changes. Extreme-price and regime-specific performance is reported separately in `regime_scores.csv`.

## Intended use

Research benchmarking of daily IEX DAM price-history predictability.

## Inappropriate use

Do not use as a dispatch forecast, physical scarcity forecast, renewable-capture estimate, storage-arbitrage strategy, investment valuation, or causal estimate of generation technologies.