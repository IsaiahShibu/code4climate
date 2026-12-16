"""Live Sabha Vote: residents and judges vote on how to split rooftop solar."""

import json
from pathlib import Path
import streamlit as st

VOTES_FILE = Path("data/votes.json")

FLAT_PROFILES = {
    "101": "Flat 101 — Mrs. Rao (Retired, 1BHK • Low Usage)",
    "102": "Flat 102 — Mr. & Mrs. Kulkarni (2BHK • Moderate Usage)",
    "103": "Flat 103 — Siddharth M. (1BHK • Bachelor, Low Usage)",
    "104": "Flat 104 — The Hegde Family (2BHK • Moderate Usage)",
    "201": "Flat 201 — Ananya & Vikram (2BHK WFH • High Usage)",
    "202": "Flat 202 — Dr. Kavitha Nair (3BHK • Moderate Usage)",
    "203": "Flat 203 — Rohan & Priya (2BHK • Moderate Usage)",
    "204": "Flat 204 — Mr. Subramanian (Senior Citizen • Low Usage)",
    "301": "Flat 301 — Karthik & Sneha (3BHK + EV • Very High Usage)",
    "302": "Flat 302 — Meera Krishnan (2BHK • Moderate Usage)",
    "303": "Flat 303 — Arvind & Deepa (3BHK • High Usage)",
    "304": "Flat 304 — Farhan Ahmed (2BHK • Low Usage)",
    "401": "Flat 401 — Nandini Gowda (3BHK + AC • High Usage)",
    "402": "Flat 402 — Suresh Babu (2BHK • Moderate Usage)",
    "403": "Flat 403 — Pooja & Nikhil (3BHK WFH • High Usage)",
    "404": "Flat 404 — Mrs. D'Souza (1BHK • Low Usage)",
    "501": "Flat 501 — Vivek & Shalini (3BHK + EV • Very High Usage)",
    "502": "Flat 502 — Harish Chandra (2BHK • Moderate Usage)",
    "503": "Flat 503 — Divya Menon (2BHK • Low Usage)",
    "504": "Flat 504 — RWA Treasurer • Mr. Shetty (3BHK • High Usage)",
}

SPLIT_MODELS = {
    "equal": {
        "title": "Option A: Equal 1/20th Split",
        "desc": "Every flat gets 5% of solar units. Simple, but low-usage flats spill credits at ₹2.31/unit while high-usage flats still pay heavy BESCOM bills.",
    },
    "usage": {
        "title": "Option B: Usage-Proportional VNM (Recommended)",
        "desc": "Credits match each flat's 12-month average BESCOM usage. Near-zero spillover loss and fastest ~7.5-year payback for everyone.",
    },
    "hybrid": {
        "title": "Option C: 40% Equal + 60% Usage Hybrid",
        "desc": "Guarantees every flat a base solar share while routing extra daytime generation to high-usage homes.",
    },
}


def load_votes() -> dict:
    if VOTES_FILE.exists():
        try:
            return json.loads(VOTES_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def save_vote(flat_id: str, ballot: dict) -> None:
    VOTES_FILE.parent.mkdir(parents=True, exist_ok=True)
    votes = load_votes()
    votes[flat_id] = ballot
    VOTES_FILE.write_text(json.dumps(votes, indent=2), encoding="utf-8")


st.subheader("🗳️ Cast Your Flat's Sabha Vote")
st.caption("Each flat gets one vote. Responses update the RWA quorum in real time across all connected devices.")

votes = load_votes()
voted_count = len(votes)
quorum_target = 15  # 75% of 20 flats required for BESCOM VNM RWA resolution

# Top Live Quorum Card
with st.container(border=True):
    col_q1, col_q2, col_q3 = st.columns([2, 1, 1])
    with col_q1:
        st.markdown(f"**RWA Quorum Progress: {voted_count} of 20 Flats Voted**")
        st.progress(min(voted_count / quorum_target, 1.0))
        if voted_count >= quorum_target:
            st.success("Quorum reached (75%+)! Ready to generate the RWA Resolution on Page 5.")
        else:
            st.caption(f"Need {quorum_target - voted_count} more flat(s) to pass the 75% RWA majority threshold.")
    with col_q2:
        usage_happy = sum(1 for v in votes.values() if v.get("usage") in ("😊 Happy", "👍 OK"))
        st.metric("Support for Fair VNM", f"{usage_happy}/{voted_count or 1}")
    with col_q3:
        equal_happy = sum(1 for v in votes.values() if v.get("equal") in ("😊 Happy", "👍 OK"))
        st.metric("Support for Equal Split", f"{equal_happy}/{voted_count or 1}")

st.markdown("")

# Ballot Form + QR / Live Feed Split
left_col, right_col = st.columns([1.4, 1], gap="large")

with left_col:
    with st.container(border=True):
        selected_flat = st.selectbox(
            "1. Select Your Apartment",
            options=list(FLAT_PROFILES.keys()),
            format_func=lambda f: FLAT_PROFILES[f],
        )

        existing = votes.get(selected_flat, {})
        choices = ["😊 Happy", "👍 OK", "👎 No"]

        st.markdown("**2. Rate Each Solar-Sharing Option for Your Household**")
        ballot = {}
        for key, info in SPLIT_MODELS.items():
            st.markdown(f"**{info['title']}**")
            st.caption(info["desc"])
            default_idx = choices.index(existing[key]) if existing.get(key) in choices else 0
            ballot[key] = st.radio(
                f"Vote for {info['title']}",
                options=choices,
                index=default_idx,
                horizontal=True,
                key=f"radio_{selected_flat}_{key}",
                label_visibility="collapsed",
            )
            st.divider()

        if st.button("✅ Submit Flat Vote", type="primary", use_container_width=True):
            save_vote(selected_flat, ballot)
            st.toast(f"Vote recorded for Flat {selected_flat}!", icon="🎉")
            st.rerun()

with right_col:
    with st.container(border=True):
        st.markdown("### 📱 Vote from Your Phone")
        st.caption("Share your deployed Streamlit link so judges and neighbors can scan & vote live:")
        app_url = st.text_input(
            "Live App URL (paste Streamlit Cloud link here)",
            value="https://solarsabha.streamlit.app",
            label_visibility="collapsed",
        )
        qr_img_url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={app_url}"
        st.image(qr_img_url, width=190, caption="Scan to open SolarSabha on mobile")

    with st.container(border=True):
        st.markdown("### 📋 Recent Flat Votes")
        if not votes:
            st.info("No votes cast yet. Pick a flat on the left and submit the first vote!")
        else:
            for flat_id, v in list(votes.items())[-5:][::-1]:
                st.markdown(
                    f"**Flat {flat_id}** — Fair VNM: `{v['usage']}` • Equal: `{v['equal']}`"
                )