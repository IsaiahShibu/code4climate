import pandas as pd
import streamlit as st

from calculator import cost_after_subsidy, plant_size, rupees, saving_per_month, share_out

st.title("Who pays what?")
st.write("Solar cuts the bill for shared areas, so every flat's maintenance can come down. First, the flats have to agree how to split the cost.")

s = st.session_state
kw = plant_size(s.roof, s.units)
cost = cost_after_subsidy(kw, s.flats)
saving = min(saving_per_month(kw), s.bill)

sharing = st.radio("How should we split it?", ["Same for every flat", "By flat size"], key="sharing", horizontal=True)

with st.expander("Change the flats in your building"):
    for number in (1, 2, 3):
        how_many, size = st.columns(2)
        how_many.number_input(f"Number of {number} BHK flats", 0, 5000, key=f"count_{number}")
        size.number_input(f"Size of a {number} BHK (sq ft)", 200, 10000, step=50, key=f"size_{number}")

counts = [s.count_1, s.count_2, s.count_3]
sizes = [s.size_1, s.size_2, s.size_3]

if sum(counts) != s.flats:
    st.warning(f"These add up to {sum(counts)} flats, but you said {s.flats} on the last page. Change the flats above so they match.")
    st.stop()

by_size = sharing == "By flat size"
pays = share_out(cost, counts, sizes, by_size)
saves = share_out(saving, counts, sizes, by_size)

for column, number in zip(st.columns(3), (0, 1, 2)):
    if counts[number] == 0:
        continue
    with column.container(border=True):
        st.subheader(f"{number + 1} BHK")
        st.metric("Pays once", rupees(pays[number]))
        st.metric("Saves each month", rupees(saves[number]))

if by_size:
    st.write("Bigger flats pay more and save more. This suits a building where maintenance is charged by flat size.")
else:
    st.write("Every flat pays the same and saves the same. It's simple, but owners of small flats may feel it's too much for them.")

st.write(f"All {s.flats} flats together pay **{rupees(cost)}** and save **{rupees(saving)} a month**. Only the split changes.")
st.caption("The number of each type of flat and their sizes are made up to start with. Change them to match your building.")

if st.button("Go to the vote", type="primary"):
    st.switch_page("views/vote.py")
