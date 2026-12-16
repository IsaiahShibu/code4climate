import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from solar.flats import load_flats
from solar.money import rent_text, rupees
from solar.split import SPLITS, agreement_percentages, split_results
from solar.votes import CHOICES, count_votes, load_votes, pick_winner

COLORS = {"Happy": "#00876C", "OK": "#B9C4BF", "No": "#D97A1E"}

st.title("What the building agreed")

kw = st.session_state["plant_kw"]
flats = load_flats()
results = {name: split_results(flats, kw, name) for name in SPLITS}
savings = {name: round(r["yearly_saving"].sum()) for name, r in results.items()}


@st.fragment(run_every=3)
def live_result():
    """Redraws itself every 3 seconds, so new votes appear on their own."""
    votes = load_votes(kw)
    voted = votes["flat"].nunique()

    if voted == 0:
        st.info(f"No votes yet for the {kw} kW plant. Votes show up here on their own.")
        return

    counts = count_votes(votes, SPLITS)
    winner = pick_winner(counts, savings)
    everyone_voted = voted == len(flats)

    columns = st.columns([2, 1, 1])
    columns[0].metric("Winning split" if everyone_voted else "Leading split", winner)
    columns[1].metric("Flats that voted", f"{voted} of {len(flats)}")
    columns[2].metric("Building saves per year", rupees(savings[winner]))

    chart = go.Figure()
    for choice in CHOICES:
        chart.add_bar(
            y=counts.index,
            x=counts[choice],
            name=choice,
            orientation="h",
            width=0.4,
            marker=dict(color=COLORS[choice], line=dict(color="white", width=2)),
            text=[n or "" for n in counts[choice]],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(color="white" if choice == "Happy" else "#16302B", size=14),
            textangle=0,
            hovertemplate=f"{choice}: %{{x}} flats<extra></extra>",
        )
    chart.update_layout(
        barmode="stack",
        height=230,
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(orientation="h", y=1.2, x=0, traceorder="normal"),
        xaxis=dict(title="Flats", range=[0, voted], showgrid=False, dtick=max(1, voted // 5)),
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(chart, width="stretch", config={"displayModeBar": False}, key="vote-chart")
    st.caption("Fewest No votes wins. A tie goes to the most Happy votes, then to the split that saves more.")

    st.subheader("Sharing ratio for the BESCOM agreement")
    if not everyone_voted:
        st.caption(f"This can still change. {len(flats) - voted} flats haven't voted.")

    agreement = pd.DataFrame(
        {
            "Flat": results[winner]["flat"],
            "Share of solar (%)": agreement_percentages(results[winner]["share"]),
            "Pays (₹)": results[winner]["cost"].round().astype(int),
        }
    )
    rent = results[winner]["rent"]
    if rent.any():
        agreement["Roof rent per year"] = [rent_text(r) for r in rent]
    st.dataframe(
        agreement,
        hide_index=True,
        width="stretch",
        column_config={
            "Share of solar (%)": st.column_config.NumberColumn(format="%.2f"),
            "Pays (₹)": st.column_config.NumberColumn(format="localized"),
        },
    )
    st.caption(
        f"Adds up to {agreement['Share of solar (%)'].sum():.2f}%. Matching flats can differ by "
        "0.01 so that the total is exact. Flat data is simulated."
    )
    if rent.any():
        st.caption("Roof rent is paid between the flats. It adds up to zero and doesn't change the BESCOM ratio.")
    st.download_button(
        "Download as a spreadsheet",
        agreement.to_csv(index=False),
        file_name=f"solarsabha-{kw}kw-ratio.csv",
        mime="text/csv",
    )


live_result()
