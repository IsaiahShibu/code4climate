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


def agreement_percentages(shares):
    """Round shares to 2 decimals so that they still add up to exactly 100.

    Plain rounding can end at 99.99 or 100.01. So we round everything down,
    then give the missing hundredths to the flats that lost the most.
    """
    hundredths = [share * 10_000 for share in shares]
    rounded_down = [int(h) for h in hundredths]
    missing = 10_000 - sum(rounded_down)
    lost_most = sorted(
        range(len(shares)),
        key=lambda i: hundredths[i] - rounded_down[i],
        reverse=True,
    )
    for i in lost_most[:missing]:
        rounded_down[i] += 1
    return [h / 100 for h in rounded_down]
