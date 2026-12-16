"""SolarSabha: helps an apartment see if rooftop solar is worth it.

Run it with:  streamlit run app.py
"""

from pathlib import Path

import streamlit as st

st.set_page_config(page_title="SolarSabha", page_icon="☀️", layout="wide")
st.logo("assets/logo.svg", size="large")

# Starting values for the boxes people type in. They are real numbers from
# Century Saras in Yelahanka, except the roof size and flat types (made up).
# Writing each value back also makes Streamlit remember it on other pages.
START = {
    "flats": 128,
    "units": 8122,
    "bill": 75000,
    "roof": 5400,
    "count_1": 32, "count_2": 64, "count_3": 32,
    "size_1": 650, "size_2": 1100, "size_3": 1550,
    "sharing": "By flat size",
}
for name, value in START.items():
    st.session_state[name] = st.session_state.get(name, value)

pages = [
    st.Page("views/story.py", title="A real story", default=True),
    st.Page("views/apartment.py", title="Your apartment"),
    st.Page("views/sharing.py", title="Who pays what"),
    st.Page("views/vote.py", title="Vote"),
]
page = st.navigation(pages, position="top")

st.html(Path("assets/style.css"))
page.run()
