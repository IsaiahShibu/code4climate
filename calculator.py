"""All the maths for the website, in one place.

Money is in rupees. One "unit" of electricity is 1 kWh.
"""

# ---- The numbers we use ----
RATE = 5.80                # rupees saved for each unit the solar makes
UNITS_PER_KW = 1400        # units that 1 kW of panels makes in a year
COST_PER_KW = 62500        # rupees to install 1 kW
SQFT_PER_KW = 108          # roof space with no shade for 1 kW (10 square metres)
SUBSIDY_PER_KW = 18000     # rupees the government gives for each kW
SUBSIDY_KW_PER_FLAT = 3    # the subsidy stops at 3 kW for each flat...
SUBSIDY_MAX_KW = 500       # ...and at 500 kW in total
UPKEEP = 0.01              # yearly cleaning and repairs: 1% of the cost
WEAR = 0.005               # panels make 0.5% less each year
YEARS = 25                 # how long the panels last

# Number, value, where it came from
SOURCES = [
    ("Saved per unit", "₹5.80", "KERC tariff for homes and apartments (LT-1), 2026-27. Energy charge only, without tax"),
    ("Units made by 1 kW in a year", "1,400", "SolarSquare estimate. ARK Serene County's plant works out to 1,440"),
    ("Cost of 1 kW", "₹62,500", "Middle of SolarSquare's ₹60,000 to ₹65,000 range"),
    ("Roof needed for 1 kW", "108 sq ft", "MNRE rule of thumb: 10 square metres with no shade"),
    ("Subsidy for 1 kW", "₹18,000", "PM Surya Ghar, for lifts, pumps and other shared areas"),
    ("Yearly upkeep", "1% of cost", "Our assumption"),
    ("Panel wear", "0.5% a year", "Our assumption"),
]


def plant_size(roof_sqft, units_per_month):
    """The biggest plant that fits the roof, but never more than the building needs."""
    fits_on_roof = roof_sqft / SQFT_PER_KW
    building_needs = units_per_month * 12 / UNITS_PER_KW
    return min(fits_on_roof, building_needs)


def cost_after_subsidy(kw, flats):
    subsidy_kw = min(kw, flats * SUBSIDY_KW_PER_FLAT, SUBSIDY_MAX_KW)
    return kw * COST_PER_KW - subsidy_kw * SUBSIDY_PER_KW


def saving_per_month(kw):
    return kw * UNITS_PER_KW * RATE / 12


def money_each_year(cost, monthly_saving):
    """How far ahead the building is. Starts at minus the cost, then climbs."""
    money = [-cost]
    for year in range(YEARS):
        saving = monthly_saving * 12 * (1 - WEAR) ** year
        money.append(money[-1] + saving - cost * UPKEEP)
    return money


def years_to_earn_back(money):
    """The first moment the line crosses zero, or None if it never does."""
    for year in range(1, len(money)):
        if money[year] >= 0:
            gained = money[year] - money[year - 1]
            return year - 1 + -money[year - 1] / gained
    return None


def share_out(total, counts, sizes, by_size):
    """Split an amount between flats. Returns the amount for ONE flat of each type.

    counts: how many flats of each type. sizes: square feet of each type.
    """
    if by_size:
        total_sqft = sum(count * size for count, size in zip(counts, sizes))
        return [total * size / total_sqft for size in sizes]
    return [total / sum(counts)] * len(counts)


def rupees(amount):
    """Indian style: ₹22.12 lakh, or ₹33,630 when it is smaller."""
    amount = round(amount)
    if abs(amount) >= 10_000_000:
        return f"₹{amount / 10_000_000:.2f} crore"
    if abs(amount) >= 100_000:
        return f"₹{amount / 100_000:.2f} lakh"
    return f"₹{amount:,}"
