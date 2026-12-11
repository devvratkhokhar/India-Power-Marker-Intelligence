# Project Status

**Audit date:** 2026-09-13

## 1. Completed components

- Phase 1 data-feasibility decision is documented in `reports/DATA_FEASIBILITY_AUDIT.md`.
- IEX DAM daily HTML retrieval is implemented in `src/data/iex_dam.py` with bounded monthly requests, raw-file preservation, SHA-256 metadata, and schema checks for the daily table.
- IEX daily snapshot parsing preserves weighted MCP, ordinary MCP, bid volumes, MCV, and final scheduled volume.
- Deterministic raw IEX consolidation now rejects schema drift, conflicting overlaps, and missing weighted MCP; identical overlaps are deduplicated by delivery date.
- Basic daily completeness, operational lag, ex-post residual-demand arithmetic, and baseline metric helpers exist.
- The repository contains five passing tests covering the parser, daily completeness, raw consolidation, lags, and residual-demand definition.
- Documentation establishes the ex-post versus operational-forecast separation and a conservative default two-day lag.
- Research outputs now include an audited IEX-only market panel, stress proxy, walk-forward forecasts, regime scores, a report, model card, final findings, and a Streamlit monitor.

## 2. Partially completed components

- IEX raw retrievals are now consolidated by `src/data/iex_dam.py::consolidate_raw_daily`.
- A governed panel and audit artifact now exist at `data/processed/iex_dam_daily_consolidated.csv` and `data/processed/iex_dam_daily_consolidated_audit.json`; older processed fragments remain for provenance and comparison.
- Baseline scoring exists, but it is a simple in-sample-style lag benchmark over a stored panel rather than a documented expanding-window backtest.
- Feature helpers do not yet enforce an information-availability ledger or validate required columns, dates, units, and duplicate keys.
- `src/data/npp_dgr.py` only constructs NPP report URLs; it intentionally does not parse or normalize workbooks.

## 3. Missing components

- NPP/CEA workbook retrieval, schema audit, category mapping, revision handling, and completeness report.
- A validated daily master panel combining market and technology-level fundamentals.
- A source-quality report and a deterministic raw-to-processed consolidation step.
- Ex-post price-formation, residual-demand, renewable-integration, stress, regime, scenario, and explainability analyses.
- Matched-fundamental price-formation research, physical stress analysis, renewable integration, and fundamental scenarios.

## 4. Current datasets

- `data/raw/`: 57 IEX HTML files covering monthly ranges from 2022-04-01 through 2026-09-13.
- `data/metadata/`: 57 JSON retrieval manifests with source URL, range, retrieval time, filename, checksum, frequency, and units.
- `data/processed/iex_dam_daily.csv`: April 2023, 30 rows.
- `data/processed/iex_dam_daily_2023.csv`: calendar 2023, 365 rows.
- `data/processed/iex_dam_daily_remaining.csv`: 1,262 rows from 2022-04-01 through 2026-09-13.
- `data/processed/iex_dam_daily_consolidated.csv`: 1,627 deduplicated rows from all raw IEX files.
- `data/processed/iex_dam_daily_consolidated_audit.json`: 57-file consolidation audit with per-file date, duplicate, and missing-value statistics.
- `data/processed/forecast_scores.csv`: expanding-window model comparison.
- `data/processed/walk_forward_forecasts.csv`: one-row-per-date forecast record.
- `data/processed/regime_scores.csv`: market-history regime partitions.
- No NPP/CEA XLS/XLSX/PDF files are present under `data/`.

## 5. Current sample periods and coverage

- Parsed raw union: 1,627 unique daily observations, 2022-04-01 to 2026-09-13.
- Expected calendar observations over that interval: 1,627; missing dates: 0.
- Raw parsed rows: 1,718; duplicate date rows: 91, concentrated in overlapping 2023 retrievals.
- The current date is 2026-09-13; the last raw file is a partial September 2026 range through that date.

## 6. Tests

- `python -m pytest -q`: **8 passed**.
- Calling the `pytest` executable directly failed collection because its launcher did not expose the repository root on `sys.path`; the module invocation is the working test command.

## 7. Known data-quality issues

- Overlapping raw IEX retrievals exist for all of 2023 because a full-year request overlaps monthly requests; consolidation must deduplicate by delivery date and compare duplicate values before selecting a record.
- The raw IEX sample has no date gaps, but this does not yet validate field-level missingness, numeric ranges, schema drift across files, or source revisions.
- IEX publication timing is not established; market outcomes must remain ex-post and excluded from same-delivery operational predictors.
- Older processed artifacts have overlapping coverage; the consolidated panel is now the preferred source of truth for the IEX-only dataset.

## 8. Known methodological issues

- Realised demand and generation are not available in the repository, so residual demand cannot yet be tested.
- Existing baseline scores are not a leakage-controlled walk-forward evaluation and must not be presented as forecast evidence.
- No operational feature availability timestamps have been implemented in code.
- Daily market data alone cannot support an intraday fundamental model.

## 9. Current blockers

- NPP/CEA source files need to be retrieved and their historical XLS schema, category coverage, release timing, and completeness audited.
- A defensible solar/wind source is still required because the inspected NPP report schema does not contain those categories.

## 10. Research output status

- Best tested market-history model: Ridge, MAE 403.41 INR/MWh versus 468.15 INR/MWh for the one-day naive benchmark.
- Gradient boosting did not improve on Ridge and is not selected as the preferred model.
- The stress output is explicitly an observable price/spread proxy, not a physical scarcity index.
- The final senior-researcher audit scores the current implementation 55/100 because the requested fundamentals are not available.

## 11. Exact next recommended action

Retrieve a small NPP sample and validate its workbook schema, category coverage, units, reporting period, and publication/revision behavior. Then build a versioned NPP completeness report and quantify its usable overlap with the consolidated IEX panel before attempting the master panel.
