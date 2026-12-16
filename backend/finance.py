"""What a shared plant costs a society, and when it pays for itself."""

import re
from math import ceil

from backend.money import balance_by_year, plant_cost, rupees
from backend.numbers import (
    COST_PER_KW,
    MAINTENANCE_SHARE,
    PANEL_WATTS,
    PLANT_LIFE_YEARS,
    RETAIL_RATE,
    ROOF_M2_PER_KW,
    SOCIETY_SUBSIDY_MAX_KW,
    SOCIETY_SUBSIDY_PER_KW,
    UNITS_PER_KW_YEAR,
    USABLE_SHARE,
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


def number_before(words, text):
    """The number written before one of these words, like 4000 in "4,000 units"."""
    found = re.search(rf"(\d[\d,]*(?:\.\d+)?)\s*(?:{words})", text)
    return float(found[1].replace(",", "")) if found else None


def size_answer(question):
    """Do the sums if the question has a size in it: kW, units a month, or roof area."""
    text = question.lower()[:500]
    if re.search(r"\brun\b", text):  # "can 1 kW run an AC?" isn't asking for a plan
        return None
    flats = number_before("flats?|homes|houses|apartments|families|members", text)
    flats = int(flats) if flats and 1 <= flats <= 20_000 else None
    kw = number_before(r"kw(?!h)|kilo ?watt(?!.?h)", text)
    if kw and 1 <= kw <= 5000 and re.search(r"how many panels|number of panels|how much (?:space|area|roof)", text):
        panels = ceil(kw * 1000 / PANEL_WATTS)
        return (f"**{kw:g} kW** needs about **{panels:,} panels** of {PANEL_WATTS} W, and about **{kw * ROOF_M2_PER_KW:,.0f} m²** of sunny roof. "
                f"It would make about {kw * UNITS_PER_KW_YEAR / 12:,.0f} units a month in Bengaluru.")
    if kw and 1 <= kw <= 5000:
        return plan_text(society_plan(kw, flats))

    units = number_before("units|kwh", text)
    if units and 10 <= units <= 1_000_000:
        a_year = units if "year" in text or "annual" in text else units * 12
        kw = a_year / UNITS_PER_KW_YEAR
        start = f"{units:,.0f} units a {'year' if a_year == units else 'month'} needs about **{kw:,.1f} kW**, which takes about {kw * ROOF_M2_PER_KW:,.0f} m² of sunny roof.\n\n"
        return start + (plan_text(society_plan(round(kw), flats)) if kw >= 1 else "That is less than one kW, so share a plant with your neighbours.")

    feet = number_before(r"sq\.? ?f(?:ee|oo)?t|square f(?:ee|oo)t|sft", text)
    metres = feet * 0.092903 if feet else number_before(r"sq\.? ?m|square met(?:re|er)s?|m2|m²", text)
    if metres and 10 <= metres <= 200_000:
        kw = metres * USABLE_SHARE / ROOF_M2_PER_KW
        start = f"About {USABLE_SHARE:.0%} of a {metres:,.0f} m² roof can usually take panels, so it has room for about **{kw:,.1f} kW**.\n\n"
        return start + (plan_text(society_plan(round(kw), flats)) if kw >= 1 else "That is too small for a shared plant.")
    return None
