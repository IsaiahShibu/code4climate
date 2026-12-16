"""Real societies: L&T South City first, then others across India."""

import altair as alt
import pandas as pd
import streamlit as st

from backend.area import area_m2
from frontend.components.areamap import outline_map
from frontend.components.bars import bar_pair
from backend.numbers import (
    CO2_KG_PER_UNIT,
    MONTHLY_UNITS_PER_KW,
    REAL_EXAMPLE_FLATS,
    REAL_EXAMPLE_KW,
    REAL_EXAMPLE_LINK,
    ROOF_M2_PER_KW,
    SOUTH_CITY_COMMON_BILL_A_MONTH,
    SOUTH_CITY_NET_COST,
    SOUTH_CITY_PAYBACK_YEARS,
    SOUTH_CITY_SAVING_A_YEAR,
    SOUTH_CITY_SUBSIDY,
    SOUTH_CITY_UNITS_A_MONTH,
)
from backend.realmap import load_buildings
from frontend.components.society_list import societies_html
from backend.societies import load_societies, payback_from_reports, totals, with_savings, years_of_money

GREEN, GOLD, RUST, INK = "#0F766E", "#E0A100", "#B5532F", "#16302B"
LAKH, CRORE = 1_00_000, 1_00_00_000
LOW, HIGH = SOUTH_CITY_SAVING_A_YEAR
MIDDLE = (LOW + HIGH) / 2


def south_city():
    """The main example, from the roof down to the money."""
    roofs = [[(lat, lon) for lon, lat in building["roof"]] for building in load_buildings()]
    towers = [area_m2(roof) for roof, building in zip(roofs, load_buildings()) if building["height"] > 30]
    used = REAL_EXAMPLE_KW * ROOF_M2_PER_KW / sum(towers)
    co2 = SOUTH_CITY_UNITS_A_MONTH * 12 * CO2_KG_PER_UNIT / 1000

    st.header("L&T South City did it: 500 kW over 1,998 flats", anchor=False)
    st.write("Off Bannerghatta Road in Bengaluru, its roofs have run the lifts, pumps and common lights since June 2025.")
    outline_map(roofs)

    first, second, third, fourth = st.columns(4)
    first.metric("Rooftop plant", f"{REAL_EXAMPLE_KW} kW")
    second.metric("Central subsidy", f"₹{SOUTH_CITY_SUBSIDY // LAKH} lakh")
    third.metric("Saved a year, about", f"₹{MIDDLE / LAKH:.0f} lakh")
    fourth.metric("CO₂ avoided a year, about", f"{co2:,.0f} tonnes")

    bill, payback, roof = st.tabs(["The bill", "When it pays back", "The roof"])
    with bill:
        before = 12 * SOUTH_CITY_COMMON_BILL_A_MONTH
        bar_pair("Common-area power bill, a year (₹ lakh)", before / LAKH, (before - MIDDLE) / LAKH)
        st.write(f"That is about **₹{MIDDLE / REAL_EXAMPLE_FLATS:,.0f} a year for each flat**, without anyone changing a thing at home.")
    with payback:
        share = st.slider("If it saves this much a year (₹ lakh)", LOW // LAKH, HIGH // LAKH, round(MIDDLE / LAKH))
        money = years_of_money(SOUTH_CITY_NET_COST / CRORE, share * LAKH / CRORE)
        table = pd.DataFrame({"Year": range(len(money)), "₹ crore": money, "Colour": [RUST if amount < 0 else GREEN for amount in money]})
        chart = alt.Chart(table).mark_bar(cornerRadius=4).encode(
            x=alt.X("Year:O", title="Years after switching on", axis=alt.Axis(labelAngle=0)), y=alt.Y("₹ crore:Q", title="Money in hand (₹ crore)"),
            color=alt.Color("Colour:N", scale=None), tooltip=["Year", alt.Tooltip("₹ crore:Q", format=".2f")])
        st.altair_chart(chart, height=280, width="stretch")
        st.write(
            f"They paid ₹{SOUTH_CITY_NET_COST / CRORE:.2f} crore after the subsidy. At this rate it is paid back in about "
            f"**{SOUTH_CITY_NET_COST / (share * LAKH):.1f} years**. The society reports {SOUTH_CITY_PAYBACK_YEARS}. Every green bar is money the society keeps."
        )
    with roof:
        st.progress(min(used, 1.0), text=f"About {used:.0%} of the four big towers' roofs")
        st.write(
            f"{REAL_EXAMPLE_KW} kW needs about {REAL_EXAMPLE_KW * ROOF_M2_PER_KW:,} m², and we measured about {sum(towers):,.0f} m² of roof on the four big towers. "
            "They built to match what the common areas use, not to fill the roof. Power you don't use earns very little."
        )
    st.caption(
        f"Plant, cost, subsidy, savings and units are reported by [Mercom India]({REAL_EXAMPLE_LINK}), March 2026, as estimates (savings ₹{LOW // LAKH} to {HIGH // LAKH} lakh). "
        f"Our check: PVGIS predicts about {REAL_EXAMPLE_KW * sum(MONTHLY_UNITS_PER_KW) / 12:,.0f} units a month, close to their {SOUTH_CITY_UNITS_A_MONTH:,}. The article says the bill fell 30 to 40%, "
        f"but its rupee figures give {LOW / before:.0%} to {HIGH / before:.0%}. CO₂, roof area and the payback line are our own sums. Roof outlines started from OpenStreetMap and were lined up by eye."
    )

    st.subheader("How Solar Sabha helps your society do the same", anchor=False)
    st.markdown(
        "1. **Agree.** Show everyone their own building in 3D, and let Sabha write the meeting speech.\n"
        "2. **Size it.** Measure the roof and match the plant to what you use.\n"
        "3. **Pay for it.** Work out the subsidy, each flat's share and the payback.\n"
        "4. **Look after it.** Get a cleaning alert before dust eats the savings."
    )
    st.caption("L&T South City did this on its own. It is not a customer or partner of ours.")


def compare_societies():
    """Two small charts from the reports: what they save, and how fast it pays back."""
    left, right = st.columns(2)
    rows = [{"Society": s["name"], "₹ lakh a year": s["saving_lakh"], "kW": s["kw"]} for s in with_savings()]
    rows.append({"Society": "L&T South City", "₹ lakh a year": MIDDLE / LAKH, "kW": REAL_EXAMPLE_KW})
    table = pd.DataFrame(rows).sort_values("₹ lakh a year", ascending=False)
    tall = max(400, 28 * len(table) + 30)   # room for every name
    with left:
        st.markdown("**Saved a year (₹ lakh)**")
        base = alt.Chart(table).encode(y=alt.Y("Society:N", sort="-x", title=None, axis=alt.Axis(labelLimit=170)), x=alt.X("₹ lakh a year:Q", title=None), tooltip=["Society", "₹ lakh a year", "kW"])
        st.altair_chart(base.mark_bar(color=GREEN, cornerRadius=4) + base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("₹ lakh a year:Q", format=".3~r")), height=tall, width="stretch")
    paid = pd.DataFrame([*payback_from_reports(), ("L&T South City", SOUTH_CITY_PAYBACK_YEARS)], columns=["Society", "Years"]).sort_values("Years")
    with right:
        st.markdown("**Years to pay back**")
        base = alt.Chart(paid).encode(y=alt.Y("Society:N", sort="x", title=None, axis=alt.Axis(labelLimit=170)), x=alt.X("Years:Q", title=None), tooltip=["Society", alt.Tooltip("Years:Q", format=".1f")])
        st.altair_chart(base.mark_bar(color=GOLD, cornerRadius=4) + base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("Years:Q", format=".1f")), height=tall, width="stretch")


def plant_sizes():
    """Every plant side by side, biggest first."""
    rows = [{"Society": s["name"], "kW": s["kw"], "City": s["city"]} for s in load_societies() if not s.get("warning")]
    rows.append({"Society": "L&T South City", "kW": REAL_EXAMPLE_KW, "City": "Bengaluru"})
    st.markdown("**Plant size (kW)**")
    base = alt.Chart(pd.DataFrame(rows)).encode(y=alt.Y("Society:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)), x=alt.X("kW:Q", title=None), tooltip=["Society", "City", "kW"])
    st.altair_chart(base.mark_bar(color=GREEN, cornerRadius=4) + base.mark_text(align="left", dx=5, color=INK).encode(text=alt.Text("kW:Q", format=",.0f")), height=28 * len(rows) + 30, width="stretch")


@st.fragment  # picking a city redraws only this list
def society_list():
    cities = list(dict.fromkeys(s["city"] for s in load_societies()))
    city = st.pills("City", ["All", *cities], default="All", required=True, wrap=True)
    st.html(societies_html(city))


def real_examples():
    south_city()
    st.space("medium")
    st.subheader("More societies across India", anchor=False)
    figures = totals()
    st.write(f"{figures['societies']} that went solar, and one where it went wrong.")
    first, second, third, fourth = st.columns(4)
    first.metric("Societies", figures["societies"])
    second.metric("Cities", figures["cities"])
    third.metric("Solar installed", f"{figures['kw'] / 1000:.1f} MW", help="1 MW is 1,000 kW.")
    fourth.metric("Saved a year, at least", f"₹{figures['saving_lakh'] / 100:.1f} crore", help=f"Added up from the {figures['reporting']} that reported a saving in rupees.")
    compare_societies()
    plant_sizes()
    society_list()
    st.caption(
        "Figures are from the linked reports, and most are estimates by the society or its installer, not meter readings. A blank figure means the report didn't give it. Payback is the report's own, or else its cost divided by its saving. "
        f"Where we worked out CO₂ ourselves, we used {CO2_KG_PER_UNIT} kg for each unit of electricity."
    )
