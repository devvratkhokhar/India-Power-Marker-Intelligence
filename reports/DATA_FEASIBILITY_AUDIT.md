# Data Feasibility Audit

## Decision

The project should use a **daily all-India IEX DAM dataset** as its core analytical and forecasting panel, spanning **1 April 2022 through the latest fully available day at extraction**. An hourly DAM-price and market-volume panel is also directly supported by IEX. A 15-minute DAM target exists, but a matching, validated historical 15-minute all-India demand and technology-level generation panel has not been established. It is therefore excluded from the core model.

This is a methodological choice, not a data-quality concession: daily realised generation is legitimate in an **ex-post price-formation** dataset, but not in a day-ahead operational model. The operational daily model must rely on lagged fundamentals, calendar information, pre-delivery weather forecasts or separately validated forecasts, and market information known before the IEX day-ahead auction closes.

## Source validation

| Dataset | Official source and exact URL | Validated coverage/frequency | Download and format | Timing and permitted use | Status |
|---|---|---|---|---|---|
| DAM MCP, bids, MCV, final scheduled volume | [IEX DAM market snapshot](https://www.iexindia.com/market-data/day-ahead-market/market-snapshot) | 15-minute, hourly and daily; page states 15-minute data from 1 Apr 2022 | Public page exposes export and date-range filters; fields are visible in rendered tables | DAM auction on D-1; use the cleared target only after auction. Raw bid/clearing outputs are contemporaneous market outcomes and are not operational predictors for the same delivery day | **Validated—core target** |
| DAM market timing | [IEX DAM product note](https://www.iexindia.com/pdf/EM%20-%20Jan%202022.pdf) | Process description | PDF | Bids 10:00–12:00 IST on D-1; clearing and scheduling follow that session | **Validated—availability rule** |
| All-India / region generation by type | [NPP Daily Generation Reports archive](https://npp.gov.in/dgrReports) | A selected 1 Apr 2023 archive date returned XLS/PDF reports; date picker exposes historical years including 2019–2026 | Public XLS links, e.g. `https://npp.gov.in/public-reports/cea/daily/dgr/01-04-2023/dgr1-2023-04-01.xls`; report 17 is category/fuel-wise generation | Daily realised energy, published after the operating day; ex-post only unless a release timestamp and day-ahead forecast surrogate are established | **Validated—ex-post daily** |
| Hydro reservoir / outage context | [NPP Daily Generation Reports archive](https://npp.gov.in/dgrReports) | Daily report catalogue includes hydro reservoir and outage reports | Public report links; availability should be logged per date | Realised/contextual; not a same-day operational feature | **Validated—secondary ex-post** |
| Demand met and generation snapshots | [NPP MERIT dashboard](https://npp.gov.in/dashBoard/gc-map-dashboard-meritchart) | Dashboard shows “previous data” and Excel download controls | Browser-visible Excel export, but longitudinal retention, timestamp semantics, and revision policy are not documented on the public page | Do not use until a reproducible historical pull and release timing are confirmed | **Unvalidated—hold** |
| Peak demand / energy requirement | [CEA Power Supply reports](https://cea.nic.in/power-supply/?lang=en) | Monthly reports; energy and peak reports are downloadable as PDF/XLS | Public report index with monthly filter | Monthly retrospective context only; unsuitable as a daily target-side feature | **Validated—monthly context** |
| Installed generation capacity | [CEA Installed Capacity reports](https://cea.nic.in/installed-capacity-report/?lang=en) | Monthly | Public report index | Slow-moving structural context, lagged one month unless release date is captured | **Validated—monthly context** |
| Weather: temperature, wind, radiation, precipitation | [Copernicus ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land?tab=overview) | Global hourly reanalysis, Jan 1950–present, 0.1° grid; daily updates | API/download; account/API key required; CC-BY | Reanalysis is ex-post only. Operational model requires archived forecasts or lagged weather; no realised weather leakage | **Validated—ex-post; operational proxy only** |
| Market rules and reporting fields | [CERC Power Market Regulations, 2021](https://cercind.gov.in/2021/regulation/161-reg.pdf) | Current regulation page and 2021 regulation | PDF | Forms require block-wise DAM price/volume reporting monthly by the 15th of the following month; useful audit trail, not proof of a public historical bulk API | **Validated—governance/context** |

## What was not validated

1. A public, complete, machine-readable, historical 15-minute all-India demand series.
2. A public, complete, machine-readable, historical 15-minute solar and wind generation series aligned to IEX delivery blocks.
3. A bulk, stable IEX API or unrestricted all-history export endpoint. The public UI validates accessible ranges and export functionality, but the collection process must be rate-limited, cached, and checked against terms before production ingestion.
4. Publication timestamps and revision behaviour for NPP daily reports and MERIT dashboard downloads.
5. Historical operational weather forecasts; ERA5-Land is a reanalysis and cannot be treated as information available on D-1.

## Frequency and historical coverage

| Product | Target | Coverage now supported | Fundamental alignment | Recommendation |
|---|---|---|---|---|
| Core research panel | Daily weighted DAM MCP, ₹/MWh | 1 Apr 2022 onward | Daily CEA/NPP generation; daily weather aggregates; monthly capacity | **Build first** |
| Intraday descriptive extension | Hourly weighted DAM MCP, ₹/MWh | 1 Apr 2022 onward | No validated hourly all-India fundamentals | Price-shape and market-volume analysis only |
| Intraday fundamental model | 15-minute DAM MCP, ₹/MWh | Target exists from 1 Apr 2022 | Not validated | Do not build |

The core target is **daily weighted DAM MCP (₹/MWh)**. MCP alone can be influenced by isolated high-price blocks; weighted MCP better represents the cleared day. Both metrics will be retained and their divergence analysed. Daily final scheduled volume, buy bids, sell bids and MCV are outcome/context variables for ex-post analysis, not same-day operational features.

## Two analytical frameworks

### A. Ex-post price-formation analysis

Purpose: explain historically observed DAM price behaviour. It may use realised daily thermal, hydro, nuclear, solar, wind and other generation; derived renewable share; residual demand; and realised weather. It must label associations as conditional/predictive, not causal.

### B. Operational daily forecast

Purpose: estimate what could have been forecast before DAM delivery. The initial version must exclude realised same-day generation, same-day demand, realised weather, cleared DAM volume, MCP and bid curves. It will use lagged values, calendar variables, lagged capacity, and only external forecasts whose issue timestamp is demonstrably before the D-1 auction close.

## Feature availability ledger

| Feature | Delivery period | Publication/issue time | Available before D-1 DAM close? | Allowed in operational v1? |
|---|---|---|---|---|
| Target: daily weighted DAM MCP | D | Clearing on D-1 | N/A | Target only |
| Same-day buy/sell bids, MCV, final schedule | D | Clearing on D-1 | Potentially after clearing, but endogenous | No |
| D-1 and older DAM prices/volumes | D-1 or earlier | Already cleared | Yes | Yes |
| Realised daily generation by technology | D | After operations / report publication | No | No; ex-post only |
| Realised demand met | D | During/after operations | No | No; ex-post only |
| Lagged generation/demand | D-1 or earlier | Subject to verified report release | Usually, after release audit | Conditional; default to D-2 lag until verified |
| Calendar, weekday, public holiday | D | Known in advance | Yes | Yes |
| Capacity as of month-end | D | Monthly report release | If published before D-1 | Yes, lagged to known release date |
| ERA5-Land realised weather | D | Retrospective reanalysis | No | No; ex-post only |
| Archived numerical-weather forecast | D | Must be timestamped before D-1 close | To be sourced | Not yet |

## Initial hypotheses

H1. Conditional on season and calendar, residual demand adds explanatory value beyond total demand and renewable share alone.

H2. Price sensitivity is nonlinear: high residual-demand or high-ramp days have a steeper conditional association with DAM price.

H3. Renewable availability changes price formation differently by season and demand regime; the direction and magnitude are empirical questions.

H4. A stress definition combining non-price fundamentals identifies economically distinct tight-system episodes better than a price-only label.

H5. Any operational improvement over seasonal and lagged-price benchmarks must be demonstrated through rolling-origin tests, not in-sample fit.

## Risks and controls

| Risk | Control |
|---|---|
| Frequency mismatch | Core panel remains daily; no interpolation of technology generation into intraday blocks |
| Data leakage | Enforce the availability ledger in feature code and tests; preserve source/release timestamps |
| Endogeneity | Keep cleared bids/volume out of operational features; distinguish market outcome from predictor |
| Missing/revised reports | Preserve raw files, checksums and retrieval dates; publish completeness reports; never silently impute target data |
| Market-rule changes | Version rules, price caps and product changes; include regime controls and robustness splits |
| National aggregation | State explicitly that national data may mask regional congestion and local scarcity |
| Reanalysis leakage | ERA5 only in ex-post analysis until archived forecasts are sourced |

## Repository architecture

```text
data/{raw,interim,processed,metadata}/
src/{data,validation,features,analysis,models,forecasting,scenarios,visualization}/
notebooks/
tests/
reports/
config/
dashboard/
```

Each raw retrieval will have a source URL, retrieval time, SHA-256 checksum, source data date, observed publication/revision metadata, and parser version in `data/metadata/`.

## Next build stage

1. Implement read-only source clients and a retrieval manifest—starting with a small, manually audited IEX and NPP date sample.
2. Parse, reconcile units, and calculate daily completeness without modelling.
3. Produce a source-quality report that tests missingness, duplicate rows, schema drift, price caps, and category consistency.
4. Only then construct the ex-post panel and the operational feature eligibility gate.
