import pandas as pd
import streamlit as st

left, right = st.columns([1.1, 1], gap="large", vertical_alignment="center")

with left:
    st.title("This Bengaluru apartment cut its power bill by about 70%")
    st.write(
        "ARK Serene County in Whitefield has 280 flats. By 2019 it had put solar panels on its roof "
        "to help run the lifts, water pumps and shared lights. The panels cost ₹57 lakh."
    )
    if st.button("Check your apartment", type="primary"):
        st.switch_page("views/apartment.py")

with right:
    st.html(
        """
        <div class="bills">
          <div class="bill before">Before solar<b>₹1.6 lakh</b>a month</div>
          <div class="bill after">After solar<b>₹50,000</b>a month, about</div>
        </div>
        """
    )

st.caption(
    "Shared-area electricity only. The bill after solar was ₹1,13,007 for March 22 to June 1, 2019, "
    "which is about ₹50,000 a month. Reported by YourStory in June 2019."
)

st.header("Why solar works for apartments")
one, two, three = st.columns(3, gap="large")
one.subheader("The roof is empty")
one.write("Most apartment roofs hold a water tank and not much else. Panels use the space that's left.")
two.subheader("Everyone pays for lifts")
two.write("Lifts, pumps and lights run all day, and every flat pays for them through maintenance. Solar cuts that bill.")
three.subheader("The government helps")
three.write("Housing societies can get ₹18,000 for each kW of solar that runs their shared areas.")

st.header("Bengaluru apartments that went solar")
apartments = pd.read_csv("data/apartments.csv")
st.dataframe(
    apartments,
    hide_index=True,
    width="stretch",
    column_config={
        "name": "Apartment",
        "flats": st.column_config.NumberColumn("Flats", format="localized", width="small"),
        "kw": st.column_config.NumberColumn("Solar (kW)", width="small"),
        "cost_lakh": st.column_config.NumberColumn("₹ lakh", width="small"),
        "result": st.column_config.TextColumn("What happened", width="medium"),
        "kind": "Kind of number",
        "year": st.column_config.NumberColumn("Year", format="%d", width="small"),
        "link": st.column_config.LinkColumn("Source", display_text="Read", width="small"),
    },
)
