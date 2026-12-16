import streamlit as st

from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import MIN_SHARED_PLANT_KW
from solar.remember import remember

st.title("How much solar fits on the roof?")

flats = load_flats()

st.slider(
    "Plant size (kW)",
    min_value=MIN_SHARED_PLANT_KW,
    max_value=biggest_shared_plant_kw(flats),
    **remember("plant_kw"),
)
st.caption("The rules allow 5 kW up to the flats' combined sanctioned load.")

st.info("To build: roof size, water tank, shading by season and the 3D view.")
