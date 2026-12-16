import altair as alt
import pandas as pd
import streamlit as st


def bar_pair(title, without, with_solar):
    """Two bars side by side: grey without solar, green with it."""
    st.markdown(f"**{title}**")
    table = pd.DataFrame({"Case": ["Without solar", "With solar"], "Value": [without, with_solar], "Colour": ["#9AA5A3", "#0F766E"]})
    chart = alt.Chart(table).mark_bar(cornerRadius=6).encode(
        x=alt.X("Case", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Value", title=None),
        color=alt.Color("Colour", scale=None),  # use the colours exactly as written
        tooltip=["Case", "Value"],
    )
    st.altair_chart(chart, height=260, width="stretch")
