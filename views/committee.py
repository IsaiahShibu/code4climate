import pandas as pd
import streamlit as st

from solar.flats import load_flats
from solar.login import check_committee, flat_code, show_login_problem, stop_if_not_set_up
from solar.votes import clear_votes, load_votes

st.title("Committee")
stop_if_not_set_up()

if not st.session_state.get("is_committee"):
    with st.form("committee-login"):
        typed = st.text_input("Committee password", type="password")
        sent = st.form_submit_button("Sign in", type="primary")
    if sent:
        answer = check_committee(typed)
        if answer == "ok":
            st.session_state["is_committee"] = True
            st.rerun()
        show_login_problem(answer, "password")
    st.stop()

kw = st.session_state["plant_kw"]
flats = load_flats()["flat"]
voted = set(load_votes(kw)["flat"])

st.subheader("Flat codes")
st.write("Give each flat its own code. They need it to vote. Don't show this page on the big screen.")
st.dataframe(
    pd.DataFrame(
        {
            "Flat": flats,
            "Code": [flat_code(flat) for flat in flats],
            "Voted": [flat in voted for flat in flats],
        }
    ),
    hide_index=True,
    width="stretch",
)

with st.popover("Clear votes"):
    st.write(f"This deletes every vote for the {kw} kW plant. It can't be undone.")
    if st.button("Delete these votes"):
        clear_votes(kw)
        st.rerun()
