import streamlit as st

from votes import load_votes, save_vote

YES, NO = "Yes, let's do it", "Not yet"
WORRIES = ["It costs too much", "I don't trust the numbers", "I'm worried about the roof", "I'm renting", "Something else"]

# What the committee can do about each worry.
NEXT_STEP = {
    "It costs too much": "Show each flat's yearly saving, and ask banks about a loan for the association.",
    "I don't trust the numbers": "Get two or three quotes from installers and compare them with this website.",
    "I'm worried about the roof": "Ask an engineer to check the roof before anyone pays.",
    "I'm renting": "Talk to the owners of these flats, because they would be the ones paying.",
    "Something else": "Ask about it at the next meeting.",
}

st.title("Should our building go solar?")
flats = st.session_state.flats
left, right = st.columns([1, 1.2], gap="large")

with left:
    flat = st.number_input("Your flat's number on the list", 1, flats, value=None, placeholder=f"1 to {flats}")
    choice = st.radio("Your vote", [YES, NO], index=None)
    worry = st.radio("What's stopping you?", WORRIES, index=None) if choice == NO else None
    sharing = st.radio("If we do it, how should we split the cost?", ["Same for every flat", "By flat size"], index=None, key="vote_sharing")

    if st.button("Save my vote", type="primary"):
        if flat is None or choice is None or sharing is None or (choice == NO and worry is None):
            st.error("Answer every question first.")
        else:
            save_vote(flat, choice, worry, sharing)
            st.success(f"Saved the vote for flat {flat}. Vote again if you change your mind.")


@st.fragment(run_every=3)
def live_results():
    """Draws itself again every 3 seconds, so votes from other phones show up."""
    votes = load_votes()
    votes = votes[votes["flat"] <= flats]
    if votes.empty:
        st.info("No votes yet. They'll show up here as people vote.")
        return

    yes = (votes["choice"] == YES).sum()
    st.subheader(f"{yes} of {len(votes)} voted yes")
    st.progress(yes / len(votes))
    st.caption(f"{flats - len(votes)} flats haven't voted yet.")

    by_size = (votes["sharing"] == "By flat size").sum()
    same = len(votes) - by_size
    if by_size == same:
        st.write("**Splitting the cost:** it's a tie right now.")
    else:
        st.write(f"**Splitting the cost:** most want it {'by flat size' if by_size > same else 'the same for every flat'} ({max(by_size, same)} of {len(votes)}).")

    worries = votes["worry"].dropna().value_counts()
    if not worries.empty:
        st.subheader("What's stopping people")
        for reason, count in worries.items():
            st.write(f"**{reason}** ({count}). {NEXT_STEP[reason]}")


with right.container(border=True):
    live_results()
