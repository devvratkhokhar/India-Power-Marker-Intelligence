# India Power Market Intelligence

An evidence-first research platform examining Indian day-ahead-market (DAM) price formation, renewable integration, residual demand, market stress, and operational forecasting.

## Current phase

**Phase 1 — data feasibility and research architecture is complete.** The supported core design is a daily all-India DAM research dataset from **1 April 2022**, with an hourly DAM-price extension. No model or conclusion has been produced yet.

The governing decision is documented in [reports/DATA_FEASIBILITY_AUDIT.md](reports/DATA_FEASIBILITY_AUDIT.md). The project will not create a 15-minute fundamental model unless a separately versioned, historical, 15-minute demand-and-generation source is validated.

## Research questions

1. What fundamentals are associated with IEX DAM prices?
2. Does renewable output reshape those relationships?
3. Does residual demand add explanatory or forecasting value beyond total demand?
4. What fundamental conditions precede price stress?
5. Do those relationships improve genuinely out-of-sample forecasts?

## Principles

- Primary sources before proxies.
- Ex-post explanation and operational forecasting are separate products.
- Every forecasting feature has an availability timestamp.
- No interpolation solely to create an attractive frequency.
- Residual demand is a falsifiable hypothesis, not a premise.

## Planned layout

`src/` ingestion, validation, features, analysis, models and scenarios; `data/` immutable raw, interim and processed layers; `notebooks/` research communication; `tests/` leakage and data-quality checks; `reports/` auditable research outputs; `config/` versioned settings; `dashboard/` deferred until research is mature.

See [SOURCES.md](SOURCES.md), [DATA_DICTIONARY.md](DATA_DICTIONARY.md), [METHODOLOGY.md](METHODOLOGY.md), [ASSUMPTIONS.md](ASSUMPTIONS.md), and [LIMITATIONS.md](LIMITATIONS.md).
