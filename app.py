"""SolarSabha: helps an apartment block agree on sharing rooftop solar.

Run it with:  python -m streamlit run app.py
"""

import time
import streamlit as st
from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import MIN_SHARED_PLANT_KW

st.set_page_config(
    page_title="SolarSabha • Community Solar",
    page_icon="🌞",
    layout="wide",
)

if "intro_shown" not in st.session_state:
    splash = st.empty()
    splash.markdown(
        """
        <style>
        @keyframes c4cShimmer {
            0% { background-position: -200% center; }
            100% { background-position: 200% center; }
        }
        @keyframes c4cPulse {
            0%, 100% { opacity: 0.78; transform: scale(0.99); }
            50% { opacity: 1; transform: scale(1); }
        }
        @keyframes c4cLoadBar {
            0% { width: 0%; }
            100% { width: 100%; }
        }
        .c4c-splash-overlay {
            position: fixed;
            inset: 0;
            z-index: 999999;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            background: radial-gradient(circle at center, #0e241d 0%, #060d0b 75%);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        .c4c-shimmer-title {
            font-size: clamp(2.8rem, 7.5vw, 5.5rem);
            font-weight: 800;
            letter-spacing: 0.06em;
            background: linear-gradient(
                110deg,
                #10b981 15%,
                #a7f3d0 38%,
                #ffffff 50%,
                #fde68a 62%,
                #10b981 85%
            );
            background-size: 220% auto;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: c4cShimmer 2.2s linear infinite, c4cPulse 2.4s ease-in-out infinite;
            margin: 0;
        }
        .c4c-subtitle {
            margin-top: 0.85rem;
            color: #94a3b8;
            font-size: 0.95rem;
            letter-spacing: 0.22em;
            text-transform: uppercase;
        }
        .c4c-bar-track {
            width: min(260px, 65vw);
            height: 3px;
            background: rgba(255, 255, 255, 0.12);
            border-radius: 999px;
            overflow: hidden;
            margin-top: 1.75rem;
        }
        .c4c-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, #10b981, #fde68a);
            animation: c4cLoadBar 2.3s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }
        </style>
        <div class="c4c-splash-overlay">
            <div class="c4c-shimmer-title">SolarSabha</div>
            <div class="c4c-subtitle">Community Rooftop Solar Consensus</div>
            <div class="c4c-bar-track"><div class="c4c-bar-fill"></div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(2.4)
    splash.empty()
    st.session_state["intro_shown"] = True

# Values that more than one page needs. They survive switching pages.
# A link ending in ?kw=40 opens the app with a 40 kW plant, so every phone
# that scans the QR code votes on the same plant.
if "plant_kw" not in st.session_state:
    limit = biggest_shared_plant_kw(load_flats())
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
            <p>Turning idle apartment roofs into clean neighborhood power by replacing unfair equal splits with smart usage sharing and instant resident voting.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


pages = [
    st.Page("views/roof.py", title="1. Our Roof & Carbon", icon=":material/roofing:", default=True),
    st.Page("views/money.py", title="2. Bills & Payback", icon=":material/payments:"),
    st.Page("views/split.py", title="3. Stop Spillover Loss", icon=":material/pie_chart:"),
    st.Page("views/vote.py", title="4. Live Sabha Vote", icon=":material/how_to_vote:"),
    st.Page("views/result.py", title="5. RWA Resolution", icon=":material/task_alt:"),
]

current_page = st.navigation(pages)

with st.sidebar:
    st.markdown("### 🌿 SolarSabha")
    st.caption("Kengeri Pilot • 20 Flats • BESCOM VNM")
    st.divider()
    st.metric("Proposed Rooftop Plant", f"{st.session_state['plant_kw']} kW")
    st.caption("Simulated 20-flat Bengaluru apartment consumption dataset.")

from solar.numbers import compare_financial_scenarios, estimate_usable_roof_kw

st.subheader("Roof Geometry & Seasonal Shading Assessment")
gross_sqft = st.number_input("Gross Terrace Area (sq. ft.)", min_value=500, max_value=50000, value=3200, step=100)
c1, c2, c3, c4 = st.columns(4)
tanks = c1.checkbox("Water Tanks", value=True)
stairs = c2.checkbox("Staircase Room", value=True)
parapet = c3.checkbox("Parapet Shading", value=True)
lift = c4.checkbox("Lift Room", value=False)

roof = estimate_usable_roof_kw(gross_sqft, tanks, stairs, parapet, lift)
m1, m2, m3 = st.columns(3)
m1.metric("Shadow-Free Area", f"{roof['usable_sqft']:,.0f} sq. ft.")
m2.metric("Derated Roof Capacity", f"{roof['usable_kw']} kW")
m3.metric("Annual Generation", f"{roof['annual_kwh']:,.0f} kWh")
st.bar_chart(roof["monthly_df"].set_index("Month"))

st.subheader("Financial & Grid-Export Scenario Comparison")
scenarios_df = compare_financial_scenarios(plant_kw=roof["usable_kw"])
st.dataframe(scenarios_df, use_container_width=True, hide_index=True)

render_sabha_chrome()
current_page.run()