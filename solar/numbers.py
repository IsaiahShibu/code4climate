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

# Shade-free roof needed for one kW of panels. A rule of thumb from MNRE's
# consumer FAQ. The government's PIB note says 10 to 12.
ROOF_M2_PER_KW = 10

# Panels only go where there is no shade between these hours (sun time).
# Common installer practice, not an official rule.
SHADE_FREE_HOURS = range(9, 16)  # 9 AM to 3 PM, every hour

BENGALURU_LATITUDE = 12.97  # degrees north

# How high the sun's path is on each date, in degrees (standard astronomy).
SEASONS = {"21 March": 0.0, "21 June": 23.45, "21 December": -23.45}

# Strip left clear around the roof edge, for walking. Our own assumption.
ROOF_EDGE_M = 1

# The demo roof, water tank and neighbouring building. All made up. Metres.
DEMO_ROOF = {"length": 25, "width": 18}  # length runs east to west
DEMO_TANK = {"corner": "North-west", "size": 3, "height": 2}
DEMO_NEIGHBOUR = {"side": "South", "gap": 5, "extra_height": 8}
NEIGHBOUR_DEPTH_M = 10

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
    ("Roof space per kW", f"{ROOF_M2_PER_KW} m²", "MNRE consumer FAQ; PIB says 10 to 12", "Rule of thumb"),
    ("Shade-free hours", "9 AM to 3 PM", "Common installer practice", "Not an official rule"),
    ("Clear strip at roof edge", f"{ROOF_EDGE_M} m", "Set by our team", "Our assumption"),
    ("Demo roof, tank and neighbour", "See the Roof page", "Made up for the demo building", "Simulated"),
    ("Common area use per month", f"{COMMON_UNITS_PER_MONTH:,} units", "Made up for the demo building", "Simulated"),
]
