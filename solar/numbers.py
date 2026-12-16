"""Every fixed number the app uses, in one place.

If a judge asks "where did that number come from?", the answer is here.
All money is in rupees. One "unit" of electricity is 1 kWh.
"""

# BESCOM home tariff (LT-1) for 2026-27.
# Energy and fixed charge: checked on KERC's official Tariff Order dated 27 March
# 2025, Annexure 9. The pension surcharge and electricity tax are NOT in that
# schedule; they are from a third-party summary and not confirmed. The monthly
# fuel surcharge changes every month and is left out.
# The order also gives solar homes (load up to 10 kW) ₹25 off the fixed charge
# per kW of panels. It doesn't say if a shared plant counts, so we leave it out.
RETAIL_RATE = 5.80  # energy charge per unit, one flat rate
FIXED_CHARGE_PER_KW = 150  # per kW of sanctioned load, every month
PENSION_SURCHARGE = 0.35  # per unit
ELECTRICITY_TAX = 0.09  # on the energy charge
GRUHA_JYOTHI_UNITS = 200  # homes in the scheme can get up to this many units free
TARIFF_LINK = "https://kerc.karnataka.gov.in/uploads/96731743148968.pdf"
TAX_LINK = "https://thediscombill.com/tariffs/karnataka/"

# What BESCOM pays for a solar unit left over at the end of the month.
GENERIC_TARIFF = 3.08
SURPLUS_SHARE = 0.75
SURPLUS_RATE = GENERIC_TARIFF * SURPLUS_SHARE  # about 2.31

# Cost of the plant before any subsidy.
COST_PER_KW = 62_500

# Units one kW of panels makes in each month, January to December, in Bengaluru.
# From PVGIS (European Commission), PVcalc v5.3 at 12.97 N, 77.59 E, ERA5 weather
# 2005 to 2023, 14% system losses, panels at the best angle (17 degrees).
# The downloaded file is data/pvgis-bengaluru.json.
MONTHLY_UNITS_PER_KW = [154.47, 150.16, 158.98, 139.7, 131.14, 104.89, 96.32, 103.1, 113.14, 123.17, 113.83, 130.21]
UNITS_PER_KW_YEAR = sum(MONTHLY_UNITS_PER_KW)  # about 1,519

# Smallest plant that flats are allowed to share.
MIN_SHARED_PLANT_KW = 5

# Running costs and wear. These two are our own assumptions.
MAINTENANCE_SHARE = 0.01  # yearly upkeep, as a share of the plant's cost
YEARLY_WEAR = 0.005  # panels make this much less each year
PLANT_LIFE_YEARS = 25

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

# Parking. One bay is about 2.5 m x 5 m (our assumption). The demo block's
# 20 covered bays are made up.
PARKING_BAY_M2 = 12.5
DEMO_PARKING_BAYS = 20

# Shape of the demo block, for the 3D view. Made up.
DEMO_FLOORS = 5
FLOOR_HEIGHT_M = 3

# A real Bengaluru block that already has rooftop solar. These are figures
# reported by Mercom India (23 March 2026). We have not checked them ourselves.
REAL_EXAMPLE_LINK = "https://www.mercomindia.com/500-kw-rooftop-solar-system-cuts-apartment-power-costs-by-upto-40"
REAL_EXAMPLE_FLATS = 1_998
REAL_EXAMPLE_KW = 500

# Roof heat under tilted panels, from a UC San Diego study (Dominguez, Kleissl
# and Luvall, 2011). Measured in San Diego in April, NOT in a Bengaluru summer.
ROOF_HEAT_CUT = 0.38  # about 38% less heat reaches the roof
CEILING_COOLER_C = 2.5  # ceiling up to this much cooler in the daytime
ROOF_HEAT_LINK = "https://jacobsschool.ucsd.edu/news/release?id=1094"

# Share of an outline drawn on the map that can really take panels. The rest is
# lost to edges, water tanks, lift rooms and shade. Our own assumption.
USABLE_SHARE = 0.7

# Places the map can jump to, as (latitude, longitude). Approximate.
MAP_PLACES = {"Kengeri": (12.9081, 77.4872), "L&T South City": (12.8873, 77.5898)}

# The panel used to count panels: the 546 Wp MonoPERC module at L&T South City
# (Premier Energies, as reported by Mercom India).
PANEL_WATTS = 546

# More reported figures for L&T South City, from the same article.
SOUTH_CITY_UNITS_A_MONTH = 70_000  # their estimate
SOUTH_CITY_COMMON_BILL_A_MONTH = 15_00_000  # before solar
SOUTH_CITY_SAVING_A_YEAR = (45_00_000, 55_00_000)  # estimated range
SOUTH_CITY_NET_COST = 1_95_00_000  # after the subsidy
SOUTH_CITY_SUBSIDY = 90_00_000  # PM Surya Ghar
SOUTH_CITY_PAYBACK_YEARS = 3.5

# Floors to draw when the map doesn't say how tall a building is.
GUESSED_FLOORS = 2

# The same numbers as a table, so the app can show its sources.
SOURCES = [
    ("Energy charge per unit", f"₹{RETAIL_RATE:.2f}", "KERC Tariff Order, 27 March 2025", "Checked on the official order"),
    ("Fixed charge per kW a month", f"₹{FIXED_CHARGE_PER_KW}", "Same order", "Checked on the official order"),
    ("Surcharge and tax", f"₹{PENSION_SURCHARGE} a unit, {ELECTRICITY_TAX:.0%}", "Third-party summary (thediscombill.com)", "Not confirmed"),
    ("Payment per surplus unit", f"₹{SURPLUS_RATE:.2f}", "75% of ₹3.08, KERC 2026 rules and tariff order", "Our reading of the rules"),
    ("Plant cost per kW", f"₹{COST_PER_KW:,}", "Middle of SolarSquare's ₹60,000 to ₹65,000 range", "Seller's estimate"),
    ("Units per kW per year", f"{UNITS_PER_KW_YEAR:,.0f}", "PVGIS, European Commission", "Modelled from weather data"),
    ("Smallest shared plant", f"{MIN_SHARED_PLANT_KW} kW", "KERC 2026 rules, clause 4.5.2", "Official"),
    ("Yearly upkeep", f"{MAINTENANCE_SHARE:.0%} of cost", "Set by our team", "Our assumption"),
    ("Panel wear per year", f"{YEARLY_WEAR:.1%}", "Set by our team", "Our assumption"),
    ("Roof space per kW", f"{ROOF_M2_PER_KW} m²", "MNRE consumer FAQ; PIB says 10 to 12", "Rule of thumb"),
    ("Shade-free hours", "9 AM to 3 PM", "Common installer practice", "Not an official rule"),
    ("Clear strip at roof edge", f"{ROOF_EDGE_M} m", "Set by our team", "Our assumption"),
    ("Heat reaching the roof under panels", f"{ROOF_HEAT_CUT:.0%} less", "UC San Diego study, 2011", "Measured in San Diego"),
    ("Ceiling under panels", f"Up to {CEILING_COOLER_C} °C cooler", "Same study, daytime", "Measured in San Diego"),
    ("Demo roof, tank and neighbour", "See the 3D view", "Made up for the demo building", "Simulated"),
]

# The question helper. The two limits are our own choice, to control the AI bill.
AI_MODEL = "claude-opus-5-5"
AI_QUESTIONS_PER_VISIT = 15
AI_QUESTIONS_PER_DAY = 200  # for all visitors together

# Size of one big panel, from Waaree's 520 to 550 W datasheet (2272 x 1133 mm).
# The 546 W panel above is the same type, so we use this size for it too.
PANEL_SIZE_M = (2.272, 1.133)
# Space from one row of panels to the next, so rows don't shade each other and
# someone can walk between them to clean. Our own choice.
PANEL_ROW_GAP_M = 1.9

# Floors drawn for the real Kengeri block. The map doesn't say, so this is a guess.
KENGERI_FLOORS = 5

# CO2 kept out of the air for each solar unit. The Central Electricity Authority's
# grid average, 0.710 t for 1,000 units, as quoted by Energetica India (July 2026).
# We couldn't open the CEA's own file, so it is not confirmed there.
CO2_KG_PER_UNIT = 0.710

# Dust on the panels. The model and its two settling speeds are from Coello and
# Boyle, "Simple Model for Predicting Time Series Soiling of Photovoltaic Panels"
# (2019), as described in the pvlib documentation. It was checked by its authors
# for up to 10 g of dust on each square metre.
DUST_LINK = "https://pvlib-python.readthedocs.io/en/latest/reference/generated/pvlib.soiling.hsu.html"
FINE_DUST_SPEED = 0.0009  # metres a second, for PM2.5
COARSE_DUST_SPEED = 0.004  # metres a second, for the rest of PM10
DUSTIEST_G_M2 = 10
PANEL_TILT_DEGREES = 10  # our own choice for a flat roof

# Rain in one day that washes panels clean. 6 mm is the usual setting of another
# dust model (Kimber) in pvlib. Real panels differ.
RAIN_CLEANS_MM = 6

# The weather service describes a whole area, not one street, so we let people say
# how dusty it is around them. These multipliers are our own assumption.
SURROUNDINGS = {"Quiet street": 1, "Busy road nearby": 2, "Building work nearby": 4}

# Central subsidy (PM Surya Ghar) for a housing society's shared plant, for lifts,
# pumps and common lights. From solar.delhi.gov.in and news reports. Confirm on
# pmsuryaghar.gov.in before signing anything.
SOCIETY_SUBSIDY_PER_KW = 18_000
SOCIETY_SUBSIDY_MAX_KW = 500

# Shortest wait between two questions to the AI, in seconds. Our own choice.
AI_SECONDS_BETWEEN = 3
