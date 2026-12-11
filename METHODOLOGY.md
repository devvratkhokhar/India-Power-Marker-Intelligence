# Methodology

## Design

The project contains two deliberately separate datasets:

- **Ex-post price formation:** realised fundamentals may explain historical associations.
- **Operational forecast:** a feature may enter only if its documented issue time precedes the D-1 DAM auction cut-off.

No random splits. Forecast evaluation will use expanding-window, rolling-origin backtests and report MAE, RMSE, peak/stress/high-residual-demand error partitions where the required labels are valid.

## Residual-demand test

Residual demand will not be assumed superior. Nested, time-respecting specifications will compare total demand, renewable generation/share, residual demand, ramps, and their combinations. Incremental value requires out-of-sample improvement and a plausible, stable conditional relationship.

## Stress framework

Candidate stress labels will be built independently from price using available demand, renewable, residual-demand, ramp and thermal-dependence signals. Price extremes are a validation outcome and separate event label, not the sole stress definition.

## Evidence ledger standard

Every published finding must record: finding; sample; source versions; specification/backtest; quantitative support; economic interpretation; alternative explanations; and limitations. No commercial implication will be written without a linked ledger entry.
