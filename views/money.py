import pandas as pd
import streamlit as st

from solar.numbers import SOURCES

st.title("Is it worth the money?")
st.write(f"Plant size chosen on the Roof page: **{st.session_state['plant_kw']} kW**")

st.info("To build: cost, yearly savings and payback time.")

st.subheader("Numbers we use")
st.dataframe(
    pd.DataFrame(SOURCES, columns=["Number", "Value", "Where it comes from", "Status"]),
    hide_index=True,
    width="stretch",
)
