import json
import os
from datetime import date
import pandas as pd
import streamlit as st
from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import (
    BESCOM_VARIABLE_RATE_RS,
    BENGALURU_MONTHLY_YIELD_KWH_PER_KW,
    PM_SURYA_GHAR_RWA_SUBSIDY_KW,
    TURNKEY_COST_PER_KW_RS,
)


def _extract_flat_info(flat_item, idx: int):
    if isinstance(flat_item, dict):
        name = (
            flat_item.get("flat")
            or flat_item.get("flat_no")
            or flat_item.get("name")
            or f"Flat {idx + 1}"
        )
        kwh = float(
            flat_item.get("monthly_kwh")
            or flat_item.get("kwh")
            or flat_item.get("units")
            or 250.0
        )
        load_kw = float(
            flat_item.get("sanctioned_load_kw")
            or flat_item.get("load_kw")
            or flat_item.get("kw")
            or 3.0
        )
        return str(name), kwh, load_kw
    return f"Flat {idx + 1}", 250.0, 3.0


def _load_vote_summary(votes_path: str = "data/votes.json"):
    if not os.path.exists(votes_path):
        return 0, 0, 0
    try:
        with open(votes_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception:
        return 0, 0, 0

    records = list(raw.values()) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
    yes_votes = 0
    no_votes = 0
    for item in records:
        choice = str(item.get("vote") or item.get("choice") or item.get("decision") or item).lower()
        if any(word in choice for word in ("yes", "approve", "support", "agree")):
            yes_votes += 1
        elif any(word in choice for word in ("no", "reject", "against", "oppose")):
            no_votes += 1
    return len(records), yes_votes, no_votes


def render_result_page():
    st.title("5. Benefit-Sharing Ledger & RWA Resolution")
    st.caption("Transparent flat-by-flat cost allocation and formal KERC 2026 VNM resolution generator.")

    flats_raw = load_flats()
    parsed_flats = [_extract_flat_info(item, i) for i, item in enumerate(flats_raw)]
    num_flats = len(parsed_flats) if parsed_flats else 20

    default_kw = float(st.session_state.get("plant_kw", biggest_shared_plant_kw(flats_raw)))
    plant_kw = st.slider(
        "Approved Shared Solar Plant Capacity (kW)",
        min_value=5.0,
        max_value=max(30.0, default_kw),
        value=default_kw,
        step=0.5,
    )

    split_model = st.selectbox(
        "Select RWA Cost-Split & Benefit-Sharing Model",
        [
            "Model A: Pro-Rata by Monthly Consumption Share (Recommended)",
            "Model B: Equal Capex Split Across Participating Flats",
            "Model C: RWA Corpus-Funded (Monthly Maintenance Rebate)",
        ],
    )

    # Financial & Generation Totals
    annual_yield_per_kw = sum(BENGALURU_MONTHLY_YIELD_KWH_PER_KW.values())
    monthly_gen_kwh = (plant_kw * annual_yield_per_kw) / 12.0
    common_subsidy_kw = min(plant_kw * 0.25, num_flats * 3.0)
    net_capex = max(0.0, (plant_kw * TURNKEY_COST_PER_KW_RS) - (common_subsidy_kw * PM_SURYA_GHAR_RWA_SUBSIDY_KW))

    total_flat_kwh = sum(f[1] for f in parsed_flats) or 1.0
    ledger_rows = []
    for name, flat_kwh, load_kw in parsed_flats:
        usage_share = flat_kwh / total_flat_kwh
        if split_model.startswith("Model A"):
            capex_share = usage_share
            credit_share = usage_share
        elif split_model.startswith("Model B"):
            capex_share = 1.0 / num_flats
            credit_share = 1.0 / num_flats
        else:
            capex_share = 0.0
            credit_share = usage_share

        upfront_rs = round(net_capex * capex_share)
        credited_kwh = min(flat_kwh, monthly_gen_kwh * credit_share)
        monthly_savings_rs = round(credited_kwh * BESCOM_VARIABLE_RATE_RS)
        annual_savings_rs = monthly_savings_rs * 12
        payback_yrs = round(upfront_rs / annual_savings_rs, 1) if (upfront_rs > 0 and annual_savings_rs > 0) else 0.0

        ledger_rows.append({
            "Flat": name,
            "Sanctioned Load (kW)": load_kw,
            "Avg Monthly Bill (kWh)": round(flat_kwh),
            "VNM Credit Share (%)": round(credit_share * 100, 1),
            "Flat Upfront Cost (₹)": upfront_rs,
            "Est. Monthly Savings (₹)": monthly_savings_rs,
            "Payback (Yrs)": payback_yrs,
        })

    ledger_df = pd.DataFrame(ledger_rows)

    col1, col2, col3 = st.columns(3)
    col1.metric("Net Community Capex", f"₹{net_capex:,.0f}")
    col2.metric("Total Monthly VNM Credits", f"{monthly_gen_kwh:,.0f} kWh")
    col3.metric("Avg Flat Monthly Savings", f"₹{ledger_df['Est. Monthly Savings (₹)'].mean():,.0f}")

    st.info(
        "KERC 2026 Clause 5.4.8 Check: Ensure the RWA common-area meter (source connection) consumes at least "
        "20% of generated solar units each month so no credits lapse."
    )

    st.subheader("Flat-by-Flat Cost & Credit Allocation")
    st.dataframe(ledger_df, use_container_width=True, hide_index=True)

    st.divider()

    # Live Sabha Quorum & Resolution Output
    total_votes, yes_votes, no_votes = _load_vote_summary()
    quorum_needed = (num_flats // 2) + 1
    quorum_met = total_votes >= quorum_needed and yes_votes > no_votes
    status_label = "PASSED (Quorum & Majority Achieved)" if quorum_met else "PENDING QUORUM / ACTIVE VOTING"

    st.subheader("Live Sabha Quorum & Official RWA Resolution")
    v1, v2, v3, v4 = st.columns(4)
    v1.metric("Votes Cast", f"{total_votes} / {num_flats}")
    v2.metric("In Favor (Yes)", yes_votes)
    v3.metric("Against (No)", no_votes)
    v4.metric("Quorum Required", f"{quorum_needed} Flats")

    resolution_text = f"""# RESOLUTION OF THE RESIDENT WELFARE ASSOCIATION (RWA)
**Date:** {date.today().strftime('%d %B %Y')}
**Location:** Kengeri Residential Apartment Complex, Bengaluru, Karnataka
**Resolution Status:** {status_label}

## 1. Approval of Shared Rooftop Solar Plant (VNM)
RESOLVED THAT the General Body of the Resident Welfare Association hereby approves the installation of a **{plant_kw} kW** grid-interactive rooftop solar photovoltaic plant under the **KERC (Grid Interactive Distributed Solar Photovoltaic Plants) Regulations, 2026 — Virtual Net Metering (VNM)** framework.

## 2. Financial & Cost-Sharing Structure
- **Estimated Net Project Cost (after eligible RWA subsidy):** ₹{net_capex:,.0f}
- **Adopted Allocation Model:** {split_model}
- **Estimated Monthly Solar Generation:** {monthly_gen_kwh:,.0f} kWh
- **Source Meter Compliance:** At least 20% of monthly solar generation shall be allocated to the RWA common-area service connection per KERC Regulation 5.4.8.

## 3. Voting Record & Authorization
- **Total Eligible Flats:** {num_flats} | **Votes Recorded:** {total_votes} | **Yes:** {yes_votes} | **No:** {no_votes}
- The RWA President and Secretary are hereby authorized to submit the joint VNM application on the BESCOM DSPV portal and invite quotes from MNRE-empaneled DCR solar vendors.
"""

    st.markdown(resolution_text)
    st.download_button(
        label="Download Official RWA Resolution (.md)",
        data=resolution_text,
        file_name="SolarSabha_RWA_Resolution.md",
        mime="text/markdown",
        type="primary",
    )


# Support both direct page execution and function-call routing in app.py
if __name__ == "__main__":
    render_result_page()