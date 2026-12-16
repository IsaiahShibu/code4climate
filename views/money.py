import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from solar.flats import load_flats
from solar.money import (
    balance_by_year,
    common_area_subsidy,
    monthly_saving,
    payback_years,
    plant_cost,
    rupees,
    units_per_month,
    years_text,
)
from solar.numbers import COMMON_UNITS_PER_MONTH, MAINTENANCE_SHARE, SOURCES
from solar.split import split_results

FLATS = "The flats share it"
COMMON = "Common areas only"

st.title("Is it worth the money?")

kw = st.session_state["plant_kw"]
flats = load_flats()

st.write(f"For the **{kw} kW** plant chosen on the Roof page.")
who = st.radio("Who uses the solar?", [FLATS, COMMON], horizontal=True)

if who == FLATS:
    cost = plant_cost(kw)
    saving = split_results(flats, kw, "By electricity use")["yearly_saving"].sum()
    st.caption("No subsidy counted. Assumes the split by electricity use. The Split page compares the others.")
else:
    subsidy = common_area_subsidy(kw, len(flats))
    cost = plant_cost(kw) - subsidy
    saving = 12 * monthly_saving(units_per_month(kw), COMMON_UNITS_PER_MONTH)
    st.caption(
        f"Cost is after a {rupees(subsidy)} subsidy. Lifts, pumps and shared lights "
        f"use {COMMON_UNITS_PER_MONTH:,} units a month (simulated)."
    )

upkeep = cost * MAINTENANCE_SHARE
balance = balance_by_year(cost, saving, upkeep)

columns = st.columns(4)
columns[0].metric("Cost", rupees(cost))
columns[1].metric("Units made per year", f"{units_per_month(kw) * 12:,.0f}")
columns[2].metric("Saved in the first year", rupees(saving))
columns[3].metric("Pays for itself in", years_text(payback_years(cost, saving)))

st.subheader("Money in hand over 25 years")
chart = go.Figure(
    go.Scatter(
        x=list(range(len(balance))),
        y=[amount / 1_00_000 for amount in balance],
        mode="lines",
        line=dict(color="#00876C", width=2),
        hovertemplate="Year %{x}: ₹%{y:.2f} lakh<extra></extra>",
    )
)
chart.add_hline(y=0, line=dict(color="#16302B", width=1))
chart.update_layout(
    height=340,
    margin=dict(l=0, r=0, t=10, b=0),
    xaxis=dict(title="Years after installing", showgrid=False),
    yaxis=dict(title="₹ lakh", gridcolor="#E6EBE8", zeroline=False),
)
st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})
st.caption("Below the line, the building is still earning back the cost. Above it, the building is ahead.")

with st.expander("Numbers we use and where they come from", expanded=True):
    st.dataframe(
        pd.DataFrame(SOURCES, columns=["Number", "Value", "Where it comes from", "Status"]),
        hide_index=True,
        width="stretch",
    )
