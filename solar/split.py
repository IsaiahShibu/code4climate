"""Three ways to share one solar plant between the flats.

A share is a fraction, so 0.05 means 5% of the plant. Each flat pays the same
fraction of the cost as it gets of the electricity.
"""

from solar.money import monthly_saving, payback_years, plant_cost, units_per_month


def equal_shares(flats):
    return [1 / len(flats)] * len(flats)


def shares_by_size(flats):
    return list(flats["area_sqft"] / flats["area_sqft"].sum())


def shares_by_use(flats):
    return list(flats["monthly_units"] / flats["monthly_units"].sum())


SPLITS = {
    "Equal": equal_shares,
    "By flat size": shares_by_size,
    "By electricity use": shares_by_use,
}


def split_results(flats, kw, split_name):
    """Work out what each flat pays and gets. Returns one row per flat."""
    result = flats[["flat", "bhk", "monthly_units"]].copy()
    result["share"] = SPLITS[split_name](flats)
    result["cost"] = result["share"] * plant_cost(kw)

    result["solar_units"] = result["share"] * units_per_month(kw)
    result["used"] = result[["solar_units", "monthly_units"]].min(axis=1)
    result["left_over"] = result["solar_units"] - result["used"]

    result["yearly_saving"] = [
        12 * monthly_saving(solar, needed)
        for solar, needed in zip(result["solar_units"], result["monthly_units"])
    ]
    result["payback"] = [
        payback_years(cost, saving)
        for cost, saving in zip(result["cost"], result["yearly_saving"])
    ]
    return result
