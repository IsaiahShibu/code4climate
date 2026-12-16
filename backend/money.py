"""What a solar plant costs, what it saves, and when it pays for itself."""

from backend.numbers import (
    COST_PER_KW,
    MAINTENANCE_SHARE,
    PARKING_BAY_M2,
    PLANT_LIFE_YEARS,
    RETAIL_RATE,
    ROOF_M2_PER_KW,
    SURPLUS_RATE,
    UNITS_PER_KW_YEAR,
    YEARLY_WEAR,
)


def plant_cost(kw):
    return kw * COST_PER_KW


def units_per_month(kw):
    """Average month. Real months differ: see MONTHLY_UNITS_PER_KW."""
    return kw * UNITS_PER_KW_YEAR / 12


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


def building_saving(flats_units_per_month, kw):
    """What all the flats save in a year, sharing the solar by electricity use."""
    return 12 * monthly_saving(units_per_month(kw), flats_units_per_month)


def payback_years(cost, first_year_saving):
    """Years until the savings cover the cost, or None if 25 years isn't enough."""
    balance = balance_by_year(cost, first_year_saving, cost * MAINTENANCE_SHARE)
    for year in range(1, len(balance)):
        if balance[year] >= 0:
            gained_this_year = balance[year] - balance[year - 1]
            return (year - 1) + -balance[year - 1] / gained_this_year
    return None


def rupees(amount):
    """Write money the Indian way: ₹1.47 crore, ₹18.75 lakh, or ₹94,500 when it is smaller."""
    amount = round(amount)
    if abs(amount) >= 1_00_00_000:
        return f"₹{amount / 1_00_00_000:.2f} crore"
    if abs(amount) >= 1_00_000:
        return f"₹{amount / 1_00_000:.2f} lakh"
    return f"₹{amount:,}"


def years_text(years):
    return f"{years:.1f} years"


def bills_over_plant_life(flats_units_per_month, balance_at_end):
    """What all the flats pay for electricity over 25 years, without and with solar.

    balance_at_end is savings minus cost and upkeep, so it comes off the bill.
    Today's rate is used for every year.
    """
    without = flats_units_per_month * 12 * RETAIL_RATE * PLANT_LIFE_YEARS
    return without, without - balance_at_end


def parking_kw(bays):
    """Whole kW of panels that fit on a roof built over the parking bays."""
    return int(bays * PARKING_BAY_M2 // ROOF_M2_PER_KW)
