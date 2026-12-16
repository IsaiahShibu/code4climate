import streamlit as st

from solar.flats import load_flats

st.title("Who gets how much?")

flats = load_flats()

left, middle, right = st.columns(3)
left.metric("Flats", len(flats))
middle.metric("Units used per month", f"{flats['monthly_units'].sum():,}")
right.metric("Lowest and highest user", f"{flats['monthly_units'].min()} and {flats['monthly_units'].max()}")

st.info("To build: equal split, split by flat size, split by electricity use.")

st.subheader("The 20 flats (simulated)")
st.dataframe(
    flats,
    hide_index=True,
    width="stretch",
    column_config={
        "flat": "Flat",
        "floor": "Floor",
        "bhk": "BHK",
        "area_sqft": "Area (sq ft)",
        "monthly_units": "Units per month",
        "sanctioned_load_kw": "Sanctioned load (kW)",
    },
)
