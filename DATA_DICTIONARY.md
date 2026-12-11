# Preliminary Data Dictionary

No processed data exists at this stage. Definitions below are the approved schema contract, not claims about available observations.

| Field | Unit | Frequency | Framework | Definition / rule |
|---|---:|---|---|---|
| `delivery_date` | date, Asia/Kolkata | daily | both | DAM delivery day |
| `dam_weighted_mcp_inr_per_mwh` | ₹/MWh | daily | target | IEX weighted market-clearing price; retain source field unchanged |
| `dam_mcp_inr_per_mwh` | ₹/MWh | daily | ex-post | IEX MCP statistic for selected interval; do not substitute for weighted MCP silently |
| `dam_mcv_mwh` | MWh | daily | ex-post | IEX unconstrained market-clearing volume |
| `dam_final_scheduled_volume_mwh` | MWh | daily | ex-post | IEX final scheduled volume |
| `generation_thermal_mwh` | MWh | daily | ex-post | CEA/NPP category mapping, versioned in metadata |
| `generation_hydro_mwh` | MWh | daily | ex-post | CEA/NPP category mapping |
| `generation_solar_mwh` | MWh | daily | ex-post | Use only if category is consistently reported and audited |
| `generation_wind_mwh` | MWh | daily | ex-post | Use only if category is consistently reported and audited |
| `generation_nuclear_mwh` | MWh | daily | ex-post | CEA/NPP category mapping |
| `demand_met_mw` | MW | unknown | candidate | Excluded until NPP MERIT historical retention and timestamps are validated |
| `residual_demand_proxy_mwh` | MWh | daily | ex-post | `demand_energy_mwh - solar_mwh - wind_mwh`; only produced when demand energy is validated |
| `renewable_share` | fraction | daily | ex-post | Documented numerator/denominator; no universal definition assumed |
| `source_published_at` | ISO-8601 timestamp | per file | both | Observed/known publication timestamp; null means feature unavailable operationally |
| `retrieved_at` | ISO-8601 timestamp | per file | both | Project retrieval time, never used as proxy for source publication time |

All energy units will be standardised to MWh and power to MW. Raw values and source units remain immutable.
