import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from calculator import (
    SOURCES,
    YEARS,
    cost_after_subsidy,
    money_each_year,
    plant_size,
    rupees,
    saving_per_month,
    years_to_earn_back,
)

st.title("Is solar worth it for your apartment?")
st.write(
    "Type in your numbers. You'll find the units and the bill on the electricity bill for your shared areas. "
    "We've started with Century Saras in Yelahanka, which is a real apartment."
)

left, right = st.columns([1, 1.6], gap="large")

with left:
    flats = st.number_input("Number of flats", 2, 5000, key="flats")
    units = st.number_input("Units used by shared areas each month", 100, 500000, step=100, key="units")
    bill = st.number_input("Bill for shared areas each month (₹)", 1000, 5000000, step=1000, key="bill")
    roof = st.number_input(
        "Roof space with no shade (sq ft)", 100, 500000, step=100, key="roof",
        help="Leave out the water tank, the lift room and anything in their shadow. Our starting number is a guess.",
    )

kw = plant_size(roof, units)
cost = cost_after_subsidy(kw, flats)
saving = min(saving_per_month(kw), bill)
money = money_each_year(cost, saving)
years = years_to_earn_back(money)

with right:
    if years is None:
        st.error(f"Not worth it with these numbers. It wouldn't earn back its cost in {YEARS} years.")
    else:
        st.success(f"Worth it. A {kw:.0f} kW plant earns back its cost in about **{years:.1f} years**, and panels last about {YEARS}.")
    top = st.columns(2)
    top[0].metric("Cost after subsidy", rupees(cost))
    top[1].metric("Saved each month", rupees(saving))
    bottom = st.columns(2)
    bottom[0].metric("Bill now", f"{rupees(bill)} a month")
    bottom[1].metric("Bill with solar", f"{rupees(bill - saving)} a month")

st.header(f"Your building's money over {YEARS} years")
chart = go.Figure(
    go.Scatter(
        x=list(range(YEARS + 1)),
        y=[amount / 100000 for amount in money],
        mode="lines",
        line=dict(color="#1D4E9E", width=3),
        hovertemplate="Year %{x}: ₹%{y:.1f} lakh<extra></extra>",
    )
)
chart.add_hline(y=0, line=dict(color="#14213D", width=1))
if years is not None:
    chart.add_scatter(x=[years], y=[0], mode="markers", marker=dict(color="#FFC22E", size=15, line=dict(color="#14213D", width=2)), hoverinfo="skip")
    chart.add_annotation(x=years, y=0, text="Cost earned back", showarrow=False, xshift=14, yshift=-18, xanchor="left", font=dict(size=14))
chart.update_layout(
    height=340,
    showlegend=False,
    margin=dict(l=0, r=0, t=10, b=0),
    xaxis=dict(title="Years after installing", showgrid=False, zeroline=False),
    yaxis=dict(title="₹ lakh", gridcolor="#E3EAF4", zeroline=False),
)
st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})
st.write(f"After {YEARS} years, the building is **{rupees(abs(money[-1]))} {'ahead' if money[-1] >= 0 else 'behind'}**.")

with st.expander("Where our numbers come from"):
    st.dataframe(pd.DataFrame(SOURCES, columns=["Number", "Value", "Where it comes from"]), hide_index=True, width="stretch")
    st.caption("We assume the building uses every unit the panels make. This is an estimate, not a quote from an installer.")
