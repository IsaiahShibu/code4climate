import altair as alt
import pandas as pd
import streamlit as st

from backend.compare import bill_lines, compare, twelve_months
from backend.flats import biggest_shared_plant_kw, load_flats
from backend.money import parking_kw, rupees
from backend.numbers import DEMO_PARKING_BAYS, GRUHA_JYOTHI_UNITS, TARIFF_LINK
from backend.roof import demo_roof_kw

# The section menu belongs to the main page, so hide it here.
st.html("<style>.menu { display: none; } @media (min-width: 901px) { [data-testid='stMainBlockContainer'] { padding-right: 5rem; } }</style>")

if st.button("Back to home", icon=":material/arrow_back:"):
    st.switch_page("frontend/views/home.py")

st.title("Your month with solar")
st.write("Type in two numbers from your BESCOM bill and see what changes.")

left, right = st.columns(2)
units = left.number_input("Units you use in a month", min_value=30, max_value=2000, value=240, step=10)
load = right.number_input("Sanctioned load on your bill (kW)", min_value=1, max_value=20, value=3)

flats = load_flats()
plant = min(demo_roof_kw() + parking_kw(DEMO_PARKING_BAYS), biggest_shared_plant_kw(flats))
share = plant / len(flats)  # every flat gets an equal part of the plant
st.info(
    f"Using the whole rooftop and parking space gives a **{plant} kW** plant. "
    f"Shared equally between {len(flats)} flats, your part is **{share:.1f} kW**.",
    icon=":material/solar_power:",
)

month = compare(units, share, load)  # the average month
saved = month["bill_without"] - month["bill_with"]


def money(amount):
    return rupees(amount) if amount >= 0 else f"-{rupees(-amount)}"


first, second, third = st.columns(3)
first.metric("Average bill now", money(month["bill_without"]), border=True)
second.metric("Average bill with solar", money(month["bill_with"]), border=True)
third.metric("You are better off by", f"{rupees(saved)} a month", border=True)

st.subheader("Your bill, line by line", anchor=False)
before = bill_lines(units, load)
after = bill_lines(month["bought_with"], load)
rows = [(line, money(before[line]), money(after[line])) for line in before]
rows.append(("Credit for extra units sent to BESCOM", money(0), money(-month["credit"])))
rows.append(("Total", money(month["bill_without"]), money(month["bill_with"])))
st.table(pd.DataFrame(rows, columns=["Average month", "Without solar", "With solar"]).set_index("Average month"))

st.subheader("What you save each month", anchor=False)
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
chart_rows = [
    {"Month": name, "Saved (₹)": round(m["bill_without"] - m["bill_with"]), "Units from your share": round(m["made"])}
    for name, m in zip(names, twelve_months(units, share, load))
]
chart = alt.Chart(pd.DataFrame(chart_rows)).mark_bar(color="#0F766E", cornerRadius=5).encode(
    x=alt.X("Month:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Saved (₹):Q"),
    tooltip=["Month", "Saved (₹)", "Units from your share"],
)
st.altair_chart(chart, height=320, width="stretch")
st.success(f"Over a year you are about **{rupees(12 * saved)}** better off.", icon=":material/savings:")
if units <= GRUHA_JYOTHI_UNITS:
    st.warning(
        f"Homes using up to {GRUHA_JYOTHI_UNITS} units may get free power under Gruha Jyothi. "
        "If yours does, solar will save you much less than shown.",
        icon=":material/info:",
    )
st.caption(
    f"Unit rate and fixed charge for 2026-27 from the [official KERC order]({TARIFF_LINK}). Surcharge and tax are "
    "from a third-party summary. The fuel surcharge and the cost of the plant are not counted, nor is KERC's "
    "₹25 per kW solar rebate, as the order doesn't say if a shared plant gets it. Sunlight is from PVGIS "
    "(European Commission), Bengaluru. Solar is matched to use over a month, not by time of day."
)
