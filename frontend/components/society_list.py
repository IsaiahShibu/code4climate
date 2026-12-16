"""The list of societies as HTML. The facts and sums are in backend/societies.py."""

from html import escape

from backend.societies import co2_text, load_societies, payback


def society_row(society):
    """One society as a row of HTML. escape() keeps odd characters from breaking the page."""
    def figure(label, value, note):
        return f"<div><dt>{escape(label)}</dt><dd>{escape(value)}<small>{escape(note or '')}</small></dd></div>"

    co2, co2_note = co2_text(society)
    saving = figure("Saved a year", society["saving"], society["saving_note"]) if society["saving"] else figure("Savings", society["saving_note"], "")
    where = " · ".join(part for part in [society["place"], society["flats"]] if part).replace(" · ", ", ")
    extra = []
    if society.get("cost"):
        extra.append(figure("Cost", society["cost"], society["cost_note"]))
    if society.get("subsidy"):
        extra.append(figure("Subsidy", society["subsidy"], "reported"))
    if society["units_a_year"]:
        extra.append(figure("Units a year", f"{society['units_a_year']:,}", "expected or reported"))
    years = payback(society)
    if years:
        extra.append(figure("Pays back in", f"{years[0]:.1f} years", years[1]))
    return (
        f'<li class="{"warning" if society.get("warning") else ""}"><div class="who"><h3>{escape(society["name"])}</h3><p>{escape(where)}</p></div>'
        f'<dl>{figure("Plant", f"{society['kw']:,g} kW", society["since"])}{saving}{figure("CO₂ avoided a year", co2, co2_note)}{"".join(extra)}</dl>'
        f'<p class="setup">{escape(society["setup"])} <a href="{escape(society["link"])}" target="_blank" rel="noopener">{escape(society["source"])}</a></p></li>'
    )


def societies_html(city):
    rows = [society_row(s) for s in load_societies() if city in ("All", s["city"])]
    return f'<ul class="societies">{"".join(rows)}</ul>'
