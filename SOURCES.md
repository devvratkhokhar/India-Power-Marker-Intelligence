# Sources

This inventory contains only sources considered during Phase 1. Each pipeline run will add a retrieval date, exact endpoint, file checksum and parser version to the source manifest.

| Publisher | Resource | URL | Use | Access / caveat |
|---|---|---|---|---|
| Indian Energy Exchange | DAM market snapshot | https://www.iexindia.com/market-data/day-ahead-market/market-snapshot | DAM MCP, weighted MCP, bids, cleared and scheduled volume | Public UI/export; page says 15-minute data from 1 Apr 2022; bulk/API stability unvalidated |
| Indian Energy Exchange | DAM process note | https://www.iexindia.com/pdf/EM%20-%20Jan%202022.pdf | D-1 auction and scheduling timing | PDF; confirm current rules before modelling a later sample |
| Central Electricity Authority / National Power Portal | Daily Generation Reports | https://npp.gov.in/dgrReports | Realised daily all-India/region/category generation and outage context | Archive date picker and XLS reports validated for 1 Apr 2023; source-file completeness must be assessed programmatically |
| National Power Portal / MERIT India | Demand met and real-time generation dashboard | https://npp.gov.in/dashBoard/gc-map-dashboard-meritchart | Candidate demand/generation history | Historical availability and timestamps are unvalidated; excluded from core data until audited |
| Central Electricity Authority | Power Supply Reports | https://cea.nic.in/power-supply/?lang=en | Monthly peak demand and energy requirement context | Monthly, retrospective |
| Central Electricity Authority | Installed Capacity Reports | https://cea.nic.in/installed-capacity-report/?lang=en | Monthly capacity structural controls | Monthly; must be release-date lagged |
| Central Electricity Regulatory Commission | Power Market Regulations, 2021 | https://cercind.gov.in/2021/regulation/161-reg.pdf | Reporting schema and market/regulatory context | Regulations can be amended; maintain a rule-change ledger |
| Copernicus Climate Change Service | ERA5-Land | https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land?tab=overview | Ex-post hourly weather aggregates | API key/account required; CC-BY; reanalysis is not an operational forecast |
