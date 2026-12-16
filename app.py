"""SolarSabha: helps an apartment block agree on sharing rooftop solar.

Run it with:  python -m streamlit run app.py
"""

import streamlit as st

from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import MIN_SHARED_PLANT_KW
from solar.roof import demo_roof_kw

st.set_page_config(
    page_title="SolarSabha • Community Solar",
    page_icon="🌞",
    layout="wide",
)

# Values that more than one page needs. They survive switching pages.
# A link ending in ?kw=40 opens the app with a 40 kW plant, so every phone
# that scans the QR code votes on the same plant.
if "plant_kw" not in st.session_state:
    limit = min(biggest_shared_plant_kw(load_flats()), demo_roof_kw())
    asked = st.query_params.get("kw", "")
    size = int(asked) if asked.isdigit() else 30
    st.session_state["plant_kw"] = min(max(size, MIN_SHARED_PLANT_KW), limit)


def render_sabha_chrome() -> None:
    """Inject floating card styles and the top climate-tech hero banner."""
    st.markdown(
        """
        <style>
        /* Floating rounded cards for metrics, charts, and bordered containers */
        div[data-testid="stMetric"],
        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border: 1px solid #D5E5DD;
            border-radius: 16px;
            padding: 16px 20px;
            box-shadow: 0 4px 14px rgba(15, 118, 110, 0.06);
        }

        /* Friendly, tactile buttons for desktop and phone voting */
        div.stButton > button {
            border-radius: 10px;
            font-weight: 600;
            padding: 0.55rem 1.2rem;
            box-shadow: 0 2px 6px rgba(15, 118, 110, 0.16);
            transition: transform 0.1s ease;
        }
        div.stButton > button:hover {
            transform: translateY(-1px);
        }

        /* Eye-catching Hero Banner */
        .sabha-hero {
            background: linear-gradient(135deg, #0F766E 0%, #115E59 62%, #134E4A 100%);
            padding: 24px 30px;
            border-radius: 18px;
            color: #FFFFFF;
            margin-bottom: 20px;
            border-bottom: 4px solid #F59E0B;
            box-shadow: 0 8px 24px rgba(15, 118, 110, 0.16);
        }
        .sabha-pill {
            display: inline-block;
            background: rgba(245, 158, 11, 0.18);
            color: #FCD34D;
            border: 1px solid #F59E0B;
            padding: 3px 12px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }
        .sabha-hero h1 {
            margin: 0 0 6px 0;
            font-size: 1.95rem;
            font-weight: 800;
            color: #FFFFFF;
        }
        .sabha-hero p {
            margin: 0;
            font-size: 1.0rem;
            color: #E2F1EC;
        }

        /* Hide Streamlit deploy toolbar and footer noise during live pitch */
        #MainMenu, footer, .stDeployButton {
            visibility: hidden;
        }
        </style>

        <div class="sabha-hero">
            <div class="sabha-pill">☀️ CODE4CLIMATE • BENGALURU VIRTUAL NET METERING</div>
            <h1>SolarSabha — Shared Rooftop Solar Made Fair</h1>
            <p>See if rooftop solar is worth it for your building, compare fair ways to share it, and decide together.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


pages = [
    st.Page("views/why.py", title="Why solar", icon=":material/wb_sunny:", default=True),
    st.Page("views/roof.py", title="1. Our Roof", icon=":material/roofing:"),
    st.Page("views/money.py", title="2. Bills & Payback", icon=":material/payments:"),
    st.Page("views/split.py", title="3. Who Gets How Much", icon=":material/pie_chart:"),
    st.Page("views/vote.py", title="4. Live Sabha Vote", icon=":material/how_to_vote:"),
    st.Page("views/result.py", title="5. Result", icon=":material/task_alt:"),
    st.Page("views/committee.py", title="Committee", icon=":material/lock:"),
]

current_page = st.navigation(pages)

with st.sidebar:
    st.markdown("### 🌿 SolarSabha")
    st.caption("Kengeri Demo • 20 Flats • BESCOM VNM")
    st.divider()
    size_box = st.empty()
    size_box.metric("Proposed Rooftop Plant", f"{st.session_state['plant_kw']} kW")
    st.caption("Simulated 20-flat Bengaluru apartment consumption dataset.")

    flat = st.session_state.get("signed_in_flat")
    is_committee = st.session_state.get("is_committee")
    if flat or is_committee:
        names = [f"flat {flat}"] if flat else []
        names += ["the committee"] if is_committee else []
        st.write(f"Signed in as {' and '.join(names)}.")
        if st.button("Sign out"):
            st.session_state.pop("signed_in_flat", None)
            st.session_state.pop("is_committee", None)
            st.rerun()

render_sabha_chrome()
current_page.run()
# The Roof page can lower the plant size while it runs, so show it again.
size_box.metric("Proposed Rooftop Plant", f"{st.session_state['plant_kw']} kW")