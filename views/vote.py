import streamlit as st

from solar.flats import load_flats

st.title("Cast your flat's vote")

st.selectbox("Your flat", load_flats()["flat"])

st.info("To build: mark each split as Happy, OK or No, and save votes from every phone.")
