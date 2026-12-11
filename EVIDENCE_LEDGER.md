# Evidence Ledger

| ID | Finding/status | Evidence | Interpretation | Limitation |
|---|---|---|---|---|
| EL-001 | IEX daily DAM data is retrievable and complete for April 2023 | Pipeline retrieval: 30 expected / 30 observed days, zero duplicates | The IEX daily target pipeline is technically reproducible for a bounded month | This is not a full-sample completeness result |
| EL-002 | NPP daily XLS reports are machine-readable historical source files | 1 Apr 2023 reports 1 and 17 retrieved and read as binary XLS | Daily ex-post thermal, hydro, nuclear and fuel data may be feasible after schema audit | One date does not establish uninterrupted coverage or revision practice |
| EL-003 | Inspected NPP report 17 does not provide solar/wind generation | Report 17 labels coal, lignite, natural gas, diesel, nuclear and hydro only | This source alone cannot construct residual demand | Another authoritative solar/wind source is required; no proxy will be invented |
| EL-004 | No operational model may use realised same-day generation | Feature availability ledger in methodology | Prevents future-information leakage | Conservative lag timing remains to be verified source by source |
