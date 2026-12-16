import pandas as pd
import streamlit as st

from solar.flats import load_flats
from solar.login import check_flat, show_login_problem, stop_if_not_set_up
from solar.money import rupees, years_text
from solar.split import SPLITS, split_results
from solar.votes import CHOICES, load_votes, save_vote

st.title("Cast your flat's vote")

kw = st.session_state["plant_kw"]
flats = load_flats()

stop_if_not_set_up()


def show_progress(box):
    """How many flats have voted on this plant size."""
    voted = load_votes(kw)["flat"].nunique()
    box.progress(voted / len(flats), text=f"{voted} of {len(flats)} flats have voted")


progress_box = st.empty()
show_progress(progress_box)

flat = st.session_state.get("signed_in_flat")
if flat is None:
    with st.form("flat-login"):
        asked = st.selectbox("Your flat", flats["flat"], index=None, placeholder="Choose your flat")
        typed = st.text_input("Your 6-digit code", max_chars=6, help="The committee gives each flat its code.")
        sent = st.form_submit_button("Sign in", type="primary", width="stretch")
    if sent:
        if asked is None:
            st.error("Choose your flat first.")
        else:
            answer = check_flat(asked, typed)
            if answer == "ok":
                st.session_state["signed_in_flat"] = asked
                st.rerun()
            show_login_problem(answer, "code")
    st.stop()

votes = load_votes(kw)
earlier = votes[votes["flat"] == flat].set_index("split")["choice"].to_dict()

uses = flats.set_index("flat").loc[flat, "monthly_units"]
st.write(f"Flat {flat} uses **{uses} units** a month. The plant is **{kw} kW**. How do you feel about each split?")

with st.form(f"vote-{kw}-{flat}"):
    choices = {}
    for name in SPLITS:
        row = split_results(flats, kw, name).set_index("flat").loc[flat]
        payback = None if pd.isna(row["payback"]) else row["payback"]
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.write(
                f"Pay {rupees(row['cost'])} once, save {rupees(row['yearly_saving'])} a year. "
                f"Earns back its cost in: {years_text(payback).lower()}."
            )
            if row["rent"]:
                verb = "pay" if row["rent"] > 0 else "get"
                st.caption(f"This includes {rupees(abs(row['rent']))} of roof rent you {verb} each year.")
            choices[name] = st.radio(
                f"Your answer for: {name}",
                CHOICES,
                index=CHOICES.index(earlier[name]) if name in earlier else None,
                horizontal=True,
                label_visibility="collapsed",
                key=f"{kw}-{flat}-{name}",
            )
    sent = st.form_submit_button("Save vote", type="primary", width="stretch")

if sent:
    unanswered = [name for name, choice in choices.items() if choice is None]
    if unanswered:
        st.error(f"Pick an answer for: {', '.join(unanswered)}.")
    else:
        save_vote(kw, flat, choices)
        show_progress(progress_box)
        st.success(f"Saved. Flat {flat} has voted.")
elif earlier:
    st.info(f"Flat {flat} has already voted. Saving again replaces that vote.")
