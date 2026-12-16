"""Every fixed number the app uses, in one place.

If a judge asks "where did that number come from?", the answer is here.
All money is in rupees. One "unit" of electricity is 1 kWh.
"""

# What a flat saves when it uses one solar unit instead of buying it.
# NOT CONFIRMED YET: check against a real BESCOM bill.
RETAIL_RATE = 5.80

# What BESCOM pays for a solar unit left over at the end of the month.
GENERIC_TARIFF = 3.08
SURPLUS_SHARE = 0.75
SURPLUS_RATE = GENERIC_TARIFF * SURPLUS_SHARE  # about 2.31

# Cost of the plant before any subsidy.
COST_PER_KW = 62_500

# Central subsidy. Only for lifts, pumps and common lights, not for flats.
SUBSIDY_PER_KW = 18_000

# Units one kW of panels makes in a year. We will replace this with
# PVGIS data for Bengaluru.
UNITS_PER_KW_YEAR = 1_400

# Smallest plant that flats are allowed to share.
MIN_SHARED_PLANT_KW = 5

# Running costs and wear. These two are our own assumptions.
MAINTENANCE_SHARE = 0.01  # yearly upkeep, as a share of the plant's cost
YEARLY_WEAR = 0.005  # panels make this much less each year
PLANT_LIFE_YEARS = 25

# Roof rent: what a flat pays each year for every kW it takes above an equal
# share. Our own assumption. The building can agree on a different number.
ROOF_RENT_PER_KW_YEAR = 1_000

# Common areas: lifts, pumps and shared lights. Simulated, like the flats.
COMMON_UNITS_PER_MONTH = 1_500

# The subsidy covers at most this much.
SUBSIDY_KW_PER_FLAT = 3
SUBSIDY_MAX_KW = 500

# The same numbers as a table, so the app can show its sources.
SOURCES = [
    ("Saving per unit used", f"₹{RETAIL_RATE:.2f}", "To confirm on a BESCOM bill", "Not confirmed"),
    ("Payment per surplus unit", f"₹{SURPLUS_RATE:.2f}", "75% of ₹3.08, KERC 2026 rules and tariff order", "Our reading of the rules"),
    ("Plant cost per kW", f"₹{COST_PER_KW:,}", "Middle of SolarSquare's ₹60,000 to ₹65,000 range", "Seller's estimate"),
    ("Subsidy per kW", f"₹{SUBSIDY_PER_KW:,}", "PM Surya Ghar, common areas only", "Official"),
    ("Units per kW per year", f"{UNITS_PER_KW_YEAR:,}", "SolarSquare, to be replaced with PVGIS", "Seller's estimate"),
    ("Smallest shared plant", f"{MIN_SHARED_PLANT_KW} kW", "KERC 2026 rules, clause 4.5.2", "Official"),
    ("Yearly upkeep", f"{MAINTENANCE_SHARE:.0%} of cost", "Set by our team", "Our assumption"),
    ("Panel wear per year", f"{YEARLY_WEAR:.1%}", "Set by our team", "Our assumption"),
    ("Roof rent per extra kW per year", f"₹{ROOF_RENT_PER_KW_YEAR:,}", "Set by our team", "Our assumption"),
    ("Common area use per month", f"{COMMON_UNITS_PER_MONTH:,} units", "Made up for the demo building", "Simulated"),
]
import pandas as pd

# --- 2026 Karnataka / BESCOM / PM Surya Ghar Constants ---
BESCOM_ENERGY_RATE_RS = 5.80          # FY 2026-27 domestic slab rate (Rs/kWh)
BESCOM_APR_RECOVERY_RS = 0.56         # KERC APR recovery (Rs/kWh)
BESCOM_VARIABLE_RATE_RS = BESCOM_ENERGY_RATE_RS + BESCOM_APR_RECOVERY_RS  # Rs 6.36/kWh
KERC_GENERIC_DSPV_RATE_RS = 2.37      # KERC 2026 DSPV net-metering tariff
KERC_VNM_EXPORT_RATE_RS = round(0.75 * KERC_GENERIC_DSPV_RATE_RS, 2)     # 75% VNM surplus credit (~Rs 1.78/kWh)
PM_SURYA_GHAR_RWA_SUBSIDY_KW = 18000  # Rs 18,000/kW for RWA common facilities (up to 3 kW/flat)
TURNKEY_COST_PER_KW_RS = 58000        # Approx. DCR on-grid system cost incl. GST (Rs/kW)
SQFT_PER_KW = 100                     # Shadow-free roof area required per kW

# Monthly specific yield for Bengaluru (kWh per kW-peak) factoring monsoon cloud & sun-angle shading
BENGALURU_MONTHLY_YIELD_KWH_PER_KW = {
    "Jan": 132, "Feb": 136, "Mar": 152, "Apr": 146,
    "May": 138, "Jun": 108, "Jul": 96,  "Aug": 102,
    "Sep": 112, "Oct": 120, "Nov": 122, "Dec": 126,
}


def estimate_usable_roof_kw(
    gross_roof_sqft: float,
    has_water_tanks: bool = True,
    has_staircase_room: bool = True,
    has_parapet_shading: bool = True,
    has_lift_room: bool = False,
) -> dict:
    """Calculates shadow-free usable terrace area and derated solar kW capacity."""
    deductions = {}
    if has_water_tanks:
        deductions["Overhead Water Tanks & Piping"] = round(gross_roof_sqft * 0.10, 1)
    if has_staircase_room:
        deductions["Staircase Headroom & Walkways"] = round(gross_roof_sqft * 0.12, 1)
    if has_parapet_shading:
        deductions["Parapet Wall Seasonal Shadow Buffer"] = round(gross_roof_sqft * 0.08, 1)
    if has_lift_room:
        deductions["Lift Machine Room & Shadow Zone"] = round(gross_roof_sqft * 0.07, 1)

    total_deducted = sum(deductions.values())
    usable_sqft = max(0.0, round(gross_roof_sqft - total_deducted, 1))
    usable_kw = round(usable_sqft / SQFT_PER_KW, 1)
    annual_yield_per_kw = sum(BENGALURU_MONTHLY_YIELD_KWH_PER_KW.values())

    monthly_df = pd.DataFrame({
        "Month": list(BENGALURU_MONTHLY_YIELD_KWH_PER_KW.keys()),
        "Generation (kWh)": [round(y * usable_kw, 1) for y in BENGALURU_MONTHLY_YIELD_KWH_PER_KW.values()],
    })

    return {
        "gross_sqft": gross_roof_sqft,
        "deductions_sqft": deductions,
        "usable_sqft": usable_sqft,
        "usable_kw": usable_kw,
        "annual_kwh": round(usable_kw * annual_yield_per_kw, 0),
        "monthly_df": monthly_df,
    }


def compare_financial_scenarios(
    plant_kw: float,
    monthly_common_kwh: float = 900.0,
    monthly_flats_kwh: float = 5000.0,
    num_flats: int = 20,
) -> pd.DataFrame:
    """Models 3 deployment & grid-export scenarios under KERC 2026 DSPV rules."""
    annual_yield_per_kw = sum(BENGALURU_MONTHLY_YIELD_KWH_PER_KW.values())
    annual_gen_kwh = plant_kw * annual_yield_per_kw
    gross_capex = plant_kw * TURNKEY_COST_PER_KW_RS
    max_rwa_subsidy_kw = min(plant_kw, num_flats * 3.0)

    # Scenario 1: Common-Area Net Metering Only
    common_kw = min(plant_kw, round((monthly_common_kwh * 12) / annual_yield_per_kw, 1))
    s1_gen = common_kw * annual_yield_per_kw
    s1_capex = common_kw * TURNKEY_COST_PER_KW_RS
    s1_subsidy = min(common_kw, max_rwa_subsidy_kw) * PM_SURYA_GHAR_RWA_SUBSIDY_KW
    s1_net_capex = max(0.0, s1_capex - s1_subsidy)
    s1_self_used = min(s1_gen, monthly_common_kwh * 12)
    s1_exported = max(0.0, s1_gen - s1_self_used)
    s1_savings = (s1_self_used * BESCOM_VARIABLE_RATE_RS) + (s1_exported * KERC_GENERIC_DSPV_RATE_RS)

    # Scenario 2: Full Apartment Virtual Net Metering (VNM - No Central Subsidy)
    total_demand = (monthly_common_kwh + monthly_flats_kwh) * 12
    s2_credited = min(annual_gen_kwh, total_demand)
    s2_exported = max(0.0, annual_gen_kwh - s2_credited)
    s2_savings = (s2_credited * BESCOM_VARIABLE_RATE_RS) + (s2_exported * KERC_VNM_EXPORT_RATE_RS)

    # Scenario 3: Hybrid VNM + RWA Common-Facility Subsidy (Recommended)
    s3_subsidy = s1_subsidy  # Common-area share qualifies for Rs 18,000/kW RWA subsidy
    s3_net_capex = max(0.0, gross_capex - s3_subsidy)
    s3_savings = s2_savings

    rows = [
        {
            "Scenario": f"1. Common-Area Only ({common_kw} kW)",
            "Gross Capex (₹)": round(s1_capex),
            "Subsidy (₹)": round(s1_subsidy),
            "Net Capex (₹)": round(s1_net_capex),
            "Annual Savings (₹)": round(s1_savings),
            "Payback (Yrs)": round(s1_net_capex / max(s1_savings, 1), 1),
            "25-Yr Net Gain (₹)": round((s1_savings * 25) - s1_net_capex),
        },
        {
            "Scenario": f"2. Full VNM Without Subsidy ({plant_kw} kW)",
            "Gross Capex (₹)": round(gross_capex),
            "Subsidy (₹)": 0,
            "Net Capex (₹)": round(gross_capex),
            "Annual Savings (₹)": round(s2_savings),
            "Payback (Yrs)": round(gross_capex / max(s2_savings, 1), 1),
            "25-Yr Net Gain (₹)": round((s2_savings * 25) - gross_capex),
        },
        {
            "Scenario": f"3. Hybrid VNM + RWA Subsidy ({plant_kw} kW)",
            "Gross Capex (₹)": round(gross_capex),
            "Subsidy (₹)": round(s3_subsidy),
            "Net Capex (₹)": round(s3_net_capex),
            "Annual Savings (₹)": round(s3_savings),
            "Payback (Yrs)": round(s3_net_capex / max(s3_savings, 1), 1),
            "25-Yr Net Gain (₹)": round((s3_savings * 25) - s3_net_capex),
        },
    ]
    return pd.DataFrame(rows)