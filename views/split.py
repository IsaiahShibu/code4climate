import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from solar.flats import load_flats
from solar.money import rent_text, rupees, years_text
from solar.numbers import ROOF_RENT_PER_KW_YEAR
from solar.remember import remember
from solar.split import ROOF_RENT_SPLIT, SPLITS, split_results

st.title("Who gets how much?")

kw = st.session_state["plant_kw"]
flats = load_flats()
results = {name: split_results(flats, kw, name) for name in SPLITS}

st.write(f"Four ways to share the **{kw} kW** plant. Each flat pays the same percentage of the cost as it gets of the solar.")

names = list(SPLITS)
chosen = st.radio("Split", names, horizontal=True, **remember("split_name", names[0]))
result = results[chosen]

totals = {name: r["yearly_saving"].sum() for name, r in results.items()}
# Rounded, so that tiny decimal differences don't decide between equal splits.
best = max(totals, key=lambda name: round(totals[name]))
lost = totals[best] - totals[chosen]

columns = st.columns(3)
columns[0].metric("Building saves per year", rupees(totals[chosen]))
columns[1].metric("Solar left over per month", f"{result['left_over'].sum():,.0f} units")
columns[2].metric("Flats with left-over solar", f"{(result['left_over'] > 0.5).sum()} of {len(flats)}")

if lost >= 1:
    st.warning(
        f"This split earns the building **{rupees(lost)} a year less** than splitting "
        f"{best.lower()}. Some flats get solar they can't use, and it sells for less than half price."
    )
else:
    st.success("No split earns the building more at this plant size.")

if chosen == ROOF_RENT_SPLIT:
    st.info(
        f"Flats that take more than an equal share of the plant pay ₹{ROOF_RENT_PER_KW_YEAR:,} a year "
        "for each extra kW. That money goes to the flats that take less. The building as a whole "
        "saves the same as splitting by electricity use."
    )

st.subheader("Solar each flat gets per month")
chart = go.Figure()
for column, label, color in [
    ("used", "Used by the flat", "#00876C"),
    ("left_over", "Left over, sold cheaply", "#D97A1E"),
]:
    chart.add_bar(
        x=result["flat"],
        y=result[column],
        name=label,
        marker=dict(color=color, line=dict(color="white", width=1)),
        hovertemplate="%{y:.0f} units",
    )
chart.update_layout(
    barmode="stack",
    bargap=0.35,
    height=340,
    margin=dict(l=0, r=0, t=10, b=0),
    hovermode="x unified",
    legend=dict(orientation="h", y=1.12, x=0, traceorder="normal"),
    xaxis=dict(title="Flat", type="category"),
    yaxis=dict(title="Units per month", gridcolor="#E6EBE8"),
)
st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})

st.subheader("Compare the four splits")
st.dataframe(
    pd.DataFrame(
        {
            "Split": names,
            "Building saves per year": [rupees(totals[n]) for n in names],
            "Left over per month": [f"{results[n]['left_over'].sum():,.0f} units" for n in names],
            "Slowest flat to earn back its cost": [
                years_text(None if results[n]["payback"].isna().any() else results[n]["payback"].max())
                for n in names
            ],
        }
    ),
    hide_index=True,
    width="stretch",
)

st.subheader("Every flat")
st.dataframe(
    pd.DataFrame(
        {
            "Flat": result["flat"],
            "BHK": result["bhk"],
            "Uses per month": result["monthly_units"],
            "Share of solar": [f"{share:.2%}" for share in result["share"]],
            "Pays": [rupees(cost) for cost in result["cost"]],
            "Roof rent per year": [rent_text(rent) for rent in result["rent"]],
            "Saves per year": [rupees(saving) for saving in result["yearly_saving"]],
            "Earns it back in": [years_text(None if pd.isna(y) else y) for y in result["payback"]],
        }
    ),
    hide_index=True,
    width="stretch",
)
st.caption("Flat data is simulated. Solar is matched to each flat's use by month, which is simpler than the real time-of-day rule.")
