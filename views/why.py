import pandas as pd
import streamlit as st

from solar.flats import load_flats
from solar.money import balance_by_year, payback_years, plant_cost, rupees, years_text
from solar.numbers import MAINTENANCE_SHARE, PLANT_LIFE_YEARS
from solar.remember import remember
from solar.split import SPLITS, split_results

st.title("Why solar?")

kw = st.session_state["plant_kw"]
flats = load_flats()

st.subheader(f"The whole building, with a {kw} kW plant")
cost = plant_cost(kw)
saving = split_results(flats, kw, "By electricity use")["yearly_saving"].sum()
payback = payback_years(cost, saving)
total = balance_by_year(cost, saving, cost * MAINTENANCE_SHARE)[-1]

columns = st.columns(2)
columns[0].metric("Cost", rupees(cost))
columns[1].metric("Saving in the first year", rupees(saving))
columns[0].metric("Pays for itself in", "Never" if payback is None else years_text(payback))
columns[1].metric(f"Total after {PLANT_LIFE_YEARS} years", rupees(total))
if payback is None:
    st.error(f"This plant never pays for itself in {PLANT_LIFE_YEARS} years.")
st.caption("The total is savings minus the cost and upkeep. Shared by electricity use. No subsidy counted.")

st.subheader("Your flat")
flat = st.selectbox("Choose a flat", flats["flat"], **remember("why_flat", flats["flat"].iloc[0]))

rows = []
never = []
for name in SPLITS:
    row = split_results(flats, kw, name).set_index("flat").loc[flat]
    years = None if pd.isna(row["payback"]) else row["payback"]
    if years is None:
        never.append(name)
    rows.append(
        {
            "Split": name,
            "You pay once": rupees(row["cost"]),
            "You save in the first year": rupees(row["yearly_saving"]),
            "Pays back in": "Never" if years is None else years_text(years),
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
if never:
    st.error(f"Flat {flat} never gets its money back in {PLANT_LIFE_YEARS} years with: {', '.join(never)}.")
st.caption("Estimates. Flat data is simulated.")
