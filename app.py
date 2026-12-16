"""SolarSabha: asks an apartment block for its rooftop and parking space for solar.

Run it with:  python -m streamlit run app.py
"""

import base64
from pathlib import Path

import streamlit as st

from frontend.components.icons import sabha_link
from backend.numbers import ONLINE_ADDRESS
from backend.share import qr_picture
from frontend.views.assistant import assistant

WEB = Path(__file__).parent / "frontend" / "web"
LOGO = WEB / "logo.svg"

st.set_page_config(
    page_title="SolarSabha • Solar for your apartment",
    page_icon=str(LOGO),
    layout="wide",
)

# Loading screen, drop-down menu and styling. The file holds HTML, CSS and a
# little JavaScript that makes the menu follow you down the page.
logo = "data:image/svg+xml;base64," + base64.b64encode(LOGO.read_bytes()).decode()
page_frame = (WEB / "page_frame.html").read_text().replace("__LOGO__", logo).replace("__SABHA__", sabha_link())
page_frame = page_frame.replace("__FEEDBACK__", (WEB / "feedback.js").read_text())
st.html(page_frame, unsafe_allow_javascript=True)

pages = [
    st.Page("frontend/views/home.py", title="SolarSabha", default=True),
    st.Page("frontend/views/compare.py", title="With and without solar", url_path="compare"),
    st.Page("frontend/views/cleaning.py", title="Cleaning alert", url_path="cleaning"),
    st.Page("frontend/views/monthly.py", title="Your month with solar", url_path="monthly"),
]
page = st.navigation(pages, position="hidden")
assistant()  # the Ask Sabha pop-up. It comes before the page, so it never waits for slow parts.
if page.title != "Cleaning alert":
    with st.container(key="cleaning-shortcut"):  # always in reach, beside the sound button
        if st.button("Cleaning alert", icon=":material/cleaning_services:", key="cleaning-shortcut-button"):
            st.switch_page("frontend/views/cleaning.py")
with st.container(key="phone-shortcut"):  # a small QR button at the top
    with st.popover("Phone", icon=":material/qr_code_2:"):
        st.image(qr_picture(), width=220, alt=f"QR code that opens {ONLINE_ADDRESS}")
        st.caption("Point your phone's camera at this to open Solar Sabha, on mobile data or any Wi-Fi.")
        st.code(ONLINE_ADDRESS, language=None)
page.run()
