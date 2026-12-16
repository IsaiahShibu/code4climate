"""Four ways to share one solar plant between the flats.

A share is a fraction, so 0.05 means 5% of the plant. Each flat pays the same
fraction of the cost as it gets of the electricity.
"""

import math

from solar.money import monthly_saving, payback_years, plant_cost, units_per_month
from solar.numbers import ROOF_RENT_PER_KW_YEAR


def equal_shares(flats):
    return [1 / len(flats)] * len(flats)


def shares_by_size(flats):
    return list(flats["area_sqft"] / flats["area_sqft"].sum())


def shares_by_use(flats):
    return list(flats["monthly_units"] / flats["monthly_units"].sum())


def round_to_total(values, total):
    """Round to whole numbers that add up to exactly `total`.

    We round everything down, then give the missing ones to the values that
    lost the most.
    """
    rounded = [math.floor(v) for v in values]
    missing = total - sum(rounded)
    lost_most = sorted(range(len(values)), key=lambda i: values[i] - rounded[i], reverse=True)
    for i in lost_most[:missing]:
        rounded[i] += 1
    return rounded


def roof_rent(shares, kw):
    """What each flat pays per year for roof space, in whole rupees.

    The roof belongs to everyone, so each flat owns an equal slice. A flat that
    takes more than its slice pays. A flat that takes less gets paid, so its
    number is negative. All the numbers add up to zero.
    """
    equal_share = 1 / len(shares)
    rent = [(share - equal_share) * kw * ROOF_RENT_PER_KW_YEAR for share in shares]
    return round_to_total(rent, 0)


ROOF_RENT_SPLIT = "By use + roof rent"

SPLITS = {
    "Equal": equal_shares,
    "By flat size": shares_by_size,
    "By electricity use": shares_by_use,
    ROOF_RENT_SPLIT: shares_by_use,
}


def split_results(flats, kw, split_name):
    """Work out what each flat pays and gets. Returns one row per flat."""
    result = flats[["flat", "bhk", "monthly_units"]].copy()
    result["share"] = SPLITS[split_name](flats)
    result["cost"] = result["share"] * plant_cost(kw)

    result["solar_units"] = result["share"] * units_per_month(kw)
    result["used"] = result[["solar_units", "monthly_units"]].min(axis=1)
    result["left_over"] = result["solar_units"] - result["used"]

    from_solar = [
        12 * monthly_saving(solar, needed)
        for solar, needed in zip(result["solar_units"], result["monthly_units"])
    ]
    result["rent"] = roof_rent(result["share"], kw) if split_name == ROOF_RENT_SPLIT else 0
    result["yearly_saving"] = from_solar - result["rent"]
    result["payback"] = [
        payback_years(cost, saving, rent)
        for cost, saving, rent in zip(result["cost"], from_solar, result["rent"])
    ]
    return result


def agreement_percentages(shares):
    """Round shares to 2 decimals so that they still add up to exactly 100.

    Plain rounding can end at 99.99 or 100.01.
    """
    return [h / 100 for h in round_to_total([share * 10_000 for share in shares], 10_000)]
