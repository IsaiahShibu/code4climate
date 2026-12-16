"""Real housing societies with rooftop solar. The facts are in data/societies.json.

Every figure comes from the article linked beside it. Where the article doesn't
give one, we say so instead of guessing.
"""

import json
from html import escape
from pathlib import Path

from solar.numbers import CO2_KG_PER_UNIT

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


def society_row(society):
    """One society as a row of HTML. escape() keeps odd characters from breaking the page."""
    def figure(label, value, note):
        return f"<div><dt>{escape(label)}</dt><dd>{escape(value)}<small>{escape(note or '')}</small></dd></div>"

    co2, co2_note = co2_text(society)
    saving = figure("Saved a year", society["saving"], society["saving_note"]) if society["saving"] else figure("Savings", society["saving_note"], "")
    where = " · ".join(part for part in [society["place"], society["flats"]] if part).replace(" · ", ", ")
    return (
        f'<li class="{"warning" if society.get("warning") else ""}"><div class="who"><h3>{escape(society["name"])}</h3><p>{escape(where)}</p></div>'
        f'<dl>{figure("Plant", f"{society['kw']:,g} kW", society["since"])}{saving}{figure("CO₂ avoided a year", co2, co2_note)}</dl>'
        f'<p class="setup">{escape(society["setup"])} <a href="{escape(society["link"])}" target="_blank" rel="noopener">{escape(society["source"])}</a></p></li>'
    )


def societies_html(city):
    rows = [society_row(s) for s in load_societies() if city in ("All", s["city"])]
    return f'<ul class="societies">{"".join(rows)}</ul>'


def with_savings():
    """Societies that reported a saving in rupees, biggest plant first."""
    return sorted((s for s in load_societies() if s.get("saving_lakh")), key=lambda s: -s["kw"])


def payback_from_reports():
    """(name, years) where a report gives both the cost and the yearly saving."""
    return [(s["name"], s["cost_lakh"] / s["saving_lakh"]) for s in load_societies() if s.get("cost_lakh")]


def years_of_money(cost, saving_a_year, years=12):
    """Money in hand at the end of each year, starting with the cost paid on day one."""
    return [saving_a_year * year - cost for year in range(years + 1)]
