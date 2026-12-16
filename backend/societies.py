"""Real housing societies with rooftop solar. The facts are in data/societies.json.

Every figure comes from the article linked beside it. Where the article doesn't
give one, we say so instead of guessing.
"""

import json
from pathlib import Path

from backend.numbers import CO2_KG_PER_UNIT

FILE = Path(__file__).parent.parent / "data" / "societies.json"


def load_societies():
    return json.loads(FILE.read_text())


def co2_text(society):
    """CO2 kept out of the air in a year: as reported, or worked out from the units made."""
    if society.get("co2_reported"):
        return society["co2_reported"], society.get("co2_note", "reported")
    if society["units_a_year"]:
        return f"{society['units_a_year'] * CO2_KG_PER_UNIT / 1000:,.0f} t", "our estimate"
    return "Not reported", ""


def with_savings():
    """Societies that reported a saving in rupees, biggest plant first."""
    return sorted((s for s in load_societies() if s.get("saving_lakh")), key=lambda s: -s["kw"])


def payback(society):
    """(years, where it comes from), or None. A report's own figure wins; otherwise
    it's the reported cost divided by the reported saving, before any subsidy."""
    if society.get("payback_years"):
        return society["payback_years"], society["payback_note"]
    if society.get("cost_lakh"):
        return society["cost_lakh"] / society["saving_lakh"], "cost ÷ saving, before subsidy"
    return None


def payback_from_reports():
    """(name, years) for every society where we know the payback."""
    return [(s["name"], payback(s)[0]) for s in load_societies() if payback(s)]


def totals():
    """Headline figures for the societies that went solar (any warning story is left out)."""
    done = [s for s in load_societies() if not s.get("warning")]
    return {"societies": len(done), "kw": sum(s["kw"] for s in done), "cities": len({s["city"] for s in done}),
            "saving_lakh": sum(s.get("saving_lakh", 0) for s in done), "reporting": sum(1 for s in done if s.get("saving_lakh"))}


def years_of_money(cost, saving_a_year, years=12):
    """Money in hand at the end of each year, starting with the cost paid on day one."""
    return [saving_a_year * year - cost for year in range(years + 1)]
