from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

st.set_page_config(page_title="India DAM Intelligence", layout="wide")
st.title("India DAM Intelligence")
st.caption("IEX daily market-history monitor | Fundamentals are not available in this release")

panel = pd.read_csv(PROCESSED / "iex_dam_market_panel.csv", parse_dates=["delivery_date"])
scores = pd.read_csv(PROCESSED / "forecast_scores.csv")
forecasts = pd.read_csv(PROCESSED / "walk_forward_forecasts.csv", parse_dates=["delivery_date"])

latest = panel.iloc[-1]
first, second, third = st.columns(3)
first.metric("Latest weighted MCP", f"Rs {latest['dam_weighted_mcp_inr_per_mwh']:,.0f}/MWh")
second.metric("Latest MCV", f"{latest['dam_mcv_mwh']:,.0f} MWh")
third.metric("Stress proxy", "Flagged" if latest["market_stress_proxy"] else "Normal")

st.subheader("Daily weighted MCP")
st.line_chart(panel.set_index("delivery_date")["dam_weighted_mcp_inr_per_mwh"])

left, right = st.columns(2)
with left:
    st.subheader("Market volume")
    st.line_chart(panel.set_index("delivery_date")[["dam_mcv_mwh", "dam_final_scheduled_volume_mwh"]])
with right:
    st.subheader("Forecast model comparison")
    st.dataframe(scores, use_container_width=True, hide_index=True)

st.subheader("Walk-forward actual versus selected Ridge forecast")
chart = forecasts.set_index("delivery_date")[["actual", "ridge"]].rename(columns={"actual": "Actual", "ridge": "Ridge"})
st.line_chart(chart)

st.info("This dashboard does not display demand, generation, renewable share, residual demand, or physical scarcity because those source series have not been validated in the repository.")