"""What a shared plant costs a society, and when it pays for itself."""

import re

from solar.money import balance_by_year, plant_cost, rupees
from solar.numbers import (
    COST_PER_KW,
    MAINTENANCE_SHARE,
    PLANT_LIFE_YEARS,
    RETAIL_RATE,
    SOCIETY_SUBSIDY_MAX_KW,
    SOCIETY_SUBSIDY_PER_KW,
    UNITS_PER_KW_YEAR,
)


def society_plan(kw, flats=None):
    """The money side of a plant the society buys itself, if the building uses all its power."""
    cost = plant_cost(kw)
    subsidy = min(kw, SOCIETY_SUBSIDY_MAX_KW) * SOCIETY_SUBSIDY_PER_KW
    saving = kw * UNITS_PER_KW_YEAR * RETAIL_RATE
    upkeep = cost * MAINTENANCE_SHARE
    net = cost - subsidy
    return {
        "kw": kw, "flats": flats, "cost": cost, "subsidy": subsidy, "net": net, "saving": saving, "upkeep": upkeep,
        "payback": payback_years_after(net, saving, upkeep),
        "gain": balance_by_year(net, saving, upkeep)[-1],
    }


def payback_years_after(net, saving, upkeep):
    """Years until the savings, after upkeep, cover what the society paid."""
    balance = balance_by_year(net, saving, upkeep)
    for year in range(1, len(balance)):
        if balance[year] >= 0:
            return year - 1 + -balance[year - 1] / (balance[year] - balance[year - 1])
    return None


def plan_text(plan):
    """The plan as a short answer for the chat."""
    each = ""
    if plan["flats"]:
        each = (f"\n\n**For each of {plan['flats']} flats**, if shared equally: pay about **{rupees(plan['net'] / plan['flats'])}** once, "
                f"and save about **{rupees(plan['saving'] / plan['flats'] / 12)} a month**.")
    return (
        f"For a **{plan['kw']:g} kW** plant the society buys itself:\n\n"
        f"- Cost: about {rupees(plan['cost'])}\n"
        f"- Central subsidy: up to {rupees(plan['subsidy'])}\n"
        f"- You pay: about **{rupees(plan['net'])}**\n"
        f"- Saves: about **{rupees(plan['saving'])} a year**, less {rupees(plan['upkeep'])} for upkeep\n"
        f"- Pays for itself in about **{plan['payback']:.1f} years**\n"
        f"- Ahead by about {rupees(plan['gain'])} after {PLANT_LIFE_YEARS} years{each}\n\n"
        f"This assumes ₹{COST_PER_KW:,} a kW, ₹{RETAIL_RATE:.2f} a unit, and that the building uses all the power. "
        "Power you sell earns far less, so a plant that is too big pays back more slowly. Get three quotes before deciding."
    )


def money_answer(question):
    """Work out a plan if the question names a size, like "payback for 100 kW with 80 flats"."""
    size = re.search(r"(\d+(?:\.\d+)?)\s*(?:kw|kilowatt)", question.lower())
    if not size or not 1 <= float(size[1]) <= 5000:
        return None
    flats = re.search(r"(\d+)\s*(?:flats?|homes?|houses?|apartments?|families|units)", question.lower())
    return plan_text(society_plan(float(size[1]), int(flats[1]) if flats and int(flats[1]) else None))
