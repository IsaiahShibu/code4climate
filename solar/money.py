"""What a solar plant costs, what it saves, and when it pays for itself."""

from solar.numbers import (
    COST_PER_KW,
    MAINTENANCE_SHARE,
    PLANT_LIFE_YEARS,
    RETAIL_RATE,
    SUBSIDY_KW_PER_FLAT,
    SUBSIDY_MAX_KW,
    SUBSIDY_PER_KW,
    SURPLUS_RATE,
    UNITS_PER_KW_YEAR,
    YEARLY_WEAR,
)


def plant_cost(kw):
    return kw * COST_PER_KW


def units_per_month(kw):
    """Average month. Real months differ, and PVGIS data will show that later."""
    return kw * UNITS_PER_KW_YEAR / 12


def common_area_subsidy(kw, number_of_flats):
    """The subsidy is paid per kW, up to 3 kW per flat and 500 kW in total."""
    covered_kw = min(kw, number_of_flats * SUBSIDY_KW_PER_FLAT, SUBSIDY_MAX_KW)
    return covered_kw * SUBSIDY_PER_KW


def monthly_saving(solar_units, units_needed):
    """Used units save the full rate. Left-over units are sold for much less."""
    used = min(solar_units, units_needed)
    left_over = solar_units - used
    return used * RETAIL_RATE + left_over * SURPLUS_RATE


def balance_by_year(cost, first_year_saving, upkeep):
    """Money in hand after each year. It starts negative: the cost of the plant.

    Returns a list where position 0 is the day we pay and position 25 is year 25.
    """
    balance = [-cost]
    for year in range(PLANT_LIFE_YEARS):
        saving = first_year_saving * (1 - YEARLY_WEAR) ** year
        balance.append(balance[-1] + saving - upkeep)
    return balance


def payback_years(cost, first_year_saving, rent=0):
    """Years until the savings cover the cost, or None if 25 years isn't enough.

    rent is roof rent paid each year. It is negative for a flat that receives it.
    """
    balance = balance_by_year(cost, first_year_saving, cost * MAINTENANCE_SHARE + rent)
    for year in range(1, len(balance)):
        if balance[year] >= 0:
            gained_this_year = balance[year] - balance[year - 1]
            return (year - 1) + -balance[year - 1] / gained_this_year
    return None


def rupees(amount):
    """Write money the Indian way: ₹18.75 lakh, or ₹94,500 when it is smaller."""
    amount = round(amount)
    if abs(amount) >= 1_00_000:
        return f"₹{amount / 1_00_000:.2f} lakh"
    return f"₹{amount:,}"


def years_text(years):
    return "Over 25 years" if years is None else f"{years:.1f} years"


def rent_text(rent):
    """Positive rent is paid, negative rent is received."""
    if rent > 0:
        return f"Pays {rupees(rent)}"
    if rent < 0:
        return f"Gets {rupees(-rent)}"
    return "None"
