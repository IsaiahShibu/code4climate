import streamlit as st

from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import MIN_SHARED_PLANT_KW

st.title("How much solar fits on the roof?")

flats = load_flats()

# The slider keeps its own key, then we copy the value into plant_kw,
# because Streamlit forgets a widget's value when you leave its page.
size = st.slider(
    "Plant size (kW)",
    min_value=MIN_SHARED_PLANT_KW,
    max_value=biggest_shared_plant_kw(flats),
    value=st.session_state["plant_kw"],
)
st.session_state["plant_kw"] = size
st.caption("The rules allow 5 kW up to the flats' combined sanctioned load.")

st.info("To build: roof size, water tank, shading by season and the 3D view.")
