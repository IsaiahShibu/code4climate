"""SolarSabha: helps an apartment block agree on sharing rooftop solar.

Run it with:  streamlit run app.py
"""

import streamlit as st

from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import MIN_SHARED_PLANT_KW

st.set_page_config(page_title="SolarSabha", page_icon="☀️", layout="wide")

# Values that more than one page needs. They survive switching pages.
# A link ending in ?kw=40 opens the app with a 40 kW plant, so every phone
# that scans the QR code votes on the same plant.
if "plant_kw" not in st.session_state:
    limit = biggest_shared_plant_kw(load_flats())
    asked = st.query_params.get("kw", "")
    size = int(asked) if asked.isdigit() else 30
    st.session_state["plant_kw"] = min(max(size, MIN_SHARED_PLANT_KW), limit)

pages = [
    st.Page("views/roof.py", title="Roof", icon=":material/roofing:", default=True),
    st.Page("views/money.py", title="Money", icon=":material/payments:"),
    st.Page("views/split.py", title="Split", icon=":material/pie_chart:"),
    st.Page("views/vote.py", title="Vote", icon=":material/how_to_vote:"),
    st.Page("views/result.py", title="Result", icon=":material/task_alt:"),
    st.Page("views/committee.py", title="Committee", icon=":material/lock:"),
]

current_page = st.navigation(pages)

st.sidebar.markdown("**SolarSabha**")
st.sidebar.caption("Demo building in Kengeri with 20 flats. Flat data is simulated.")

flat = st.session_state.get("signed_in_flat")
is_committee = st.session_state.get("is_committee")
if flat or is_committee:
    names = [f"flat {flat}"] if flat else []
    names += ["the committee"] if is_committee else []
    st.sidebar.write(f"Signed in as {' and '.join(names)}.")
    if st.sidebar.button("Sign out"):
        st.session_state.pop("signed_in_flat", None)
        st.session_state.pop("is_committee", None)
        st.rerun()

current_page.run()
