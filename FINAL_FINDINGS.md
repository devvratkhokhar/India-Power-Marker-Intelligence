# Final Findings

This release is intentionally limited to findings supported by the available IEX daily market data. It does not invent conclusions about demand, generation, renewables, or residual demand.

## Finding 1

**Finding:** A lag/calendar Ridge model currently outperforms the tested naive and gradient-boosting models by walk-forward MAE.

**Evidence:** `data/processed/forecast_scores.csv`.

**Economic interpretation:** Recent market prices and calendar structure contain short-term persistence useful for a baseline market monitor.

**Confidence:** Medium.

**Limitation:** This is not a fundamentals model and does not prove that market history is economically causal.

## Finding 2

**Finding:** A one-day naive benchmark is stronger than the seven-day seasonal and rolling-mean benchmarks in the current sample.

**Evidence:** Same score table and expanding-window protocol.

**Economic interpretation:** Recent price conditions matter more than an unconditional weekly analogue for this sample.

**Confidence:** Medium.

**Limitation:** Results may vary with market-rule changes and future sample periods.

## Finding 3

**Finding:** The current stress label identifies unusual observed price/spread outcomes, not physical system stress.

**Evidence:** The label definition in `src/research.py` and `market_quality_report.json` outputs.

**Economic interpretation:** It can support retrospective market monitoring while avoiding unsupported scarcity claims.

**Confidence:** High.

**Limitation:** Demand, renewable availability, outages, and congestion are not available to validate the mechanism.

## Finding 4

**Finding:** Residual-demand and renewable-price hypotheses remain untested rather than accepted or rejected.

**Evidence:** No matched demand, solar, or wind series is present in the repository; unsupported scenarios return an explicit limitation.

**Economic interpretation:** The project preserves the central research question without converting a data gap into a false result.

**Confidence:** High.

**Limitation:** This is a scope finding, not an empirical statement about India's power system.