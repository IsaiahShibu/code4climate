import altair as alt
import pandas as pd
import streamlit as st

from frontend.components.bars import bar_pair
from backend.compare import compare
from backend.flats import biggest_shared_plant_kw, load_flats
from backend.money import parking_kw, rupees
from backend.numbers import (
    CEILING_COOLER_C,
    DEMO_PARKING_BAYS,
    RETAIL_RATE,
    ROOF_HEAT_CUT,
    ROOF_HEAT_LINK,
    TARIFF_LINK,
)
from backend.roof import demo_roof_kw


# The section menu belongs to the main page, so hide it here.
st.html("<style>.menu { display: none; } @media (min-width: 901px) { [data-testid='stMainBlockContainer'] { padding-right: 5rem; } }</style>")

if st.button("Back to home", icon=":material/arrow_back:"):
    st.switch_page("frontend/views/home.py")

st.title("With and without solar")

flats = load_flats()
kw = min(demo_roof_kw() + parking_kw(DEMO_PARKING_BAYS), biggest_shared_plant_kw(flats))
month = compare(int(flats["monthly_units"].sum()), kw, int(flats["sanctioned_load_kw"].sum()))
bill_without, bill_with = month["bill_without"], month["bill_with"]

st.subheader("One average month, whole building", anchor=False)
first, second, third = st.columns(3)
with first:
    bar_pair("Electricity bill (₹)", round(bill_without), round(bill_with))
with second:
    bar_pair("Units bought from BESCOM", round(month["bought_without"]), round(month["bought_with"]))
with third:
    bar_pair("Heat reaching the top roof (%)", 100, round(100 * (1 - ROOF_HEAT_CUT)))
if bill_with < 0:
    st.caption("A bar below zero is money BESCOM pays the building for left-over units.")

def bill_text(amount):
    return rupees(amount) if amount >= 0 else f"BESCOM pays you {rupees(-amount)}"

st.subheader("Full audit", anchor=False)
rows = [
    ("Solar plant size", "None", f"{kw} kW"),
    ("Units made a month", "0", f"{month['made']:,.0f}"),
    ("Units used a month", f"{month['bought_without']:,.0f}", f"{month['bought_without']:,.0f}"),
    ("Units bought from BESCOM", f"{month['bought_without']:,.0f}", f"{month['bought_with']:,.0f}"),
    ("Left-over units sold", "0", f"{month['left_over']:,.0f}"),
    ("Building's bill a month", bill_text(bill_without), bill_text(bill_with)),
    ("Average per flat a month", bill_text(bill_without / len(flats)), bill_text(bill_with / len(flats))),
    ("Building's bill a year", bill_text(12 * bill_without), bill_text(12 * bill_with)),
    ("Heat reaching the top roof", "100%", f"About {1 - ROOF_HEAT_CUT:.0%}"),
    ("Top-floor ceiling by day", "As now", f"Up to {CEILING_COOLER_C} °C cooler"),
]
rows.append(("Parked cars", "In the open sun", "Under a shaded roof"))
st.table(pd.DataFrame(rows, columns=["What we checked", "Without solar", "With solar"]).set_index("What we checked"))
st.caption(
    "An estimate for our made-up 20-flat block using the whole rooftop and parking space. Bills follow the "
    f"BESCOM 2026-27 home tariff (₹{RETAIL_RATE:.2f} a unit plus fixed charge, surcharge and tax) from a "
    f"[official KERC order]({TARIFF_LINK}); the surcharge and tax are from a third-party summary. The fuel "
    "surcharge, the solar rebate, Gruha Jyothi and the cost of the plant are not counted. Sunlight is PVGIS, averaged over 12 months. Solar is matched "
    "to use over a month; matching by time of day would save less. Roof heat figures are from a "
    f"[UC San Diego study]({ROOF_HEAT_LINK}) measured there in April, where the ceiling under panels was also "
    "a little warmer at night."
)

if st.button("See your own flat, month by month", type="primary", icon=":material/calendar_month:"):
    st.switch_page("frontend/views/monthly.py")
