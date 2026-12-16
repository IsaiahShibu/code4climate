import pytest

from frontend.components.society_list import societies_html
from backend.societies import co2_text, load_societies, payback_from_reports, totals, years_of_money


def test_every_society_has_a_source():
    for society in load_societies():
        assert society["link"].startswith("https://")
        assert society["kw"] > 0 and society["source"]


def test_co2_by_hand():
    # SNN Raj Greenbay: 5,50,000 units x 0.710 kg = 3,90,500 kg = 390 tonnes (390.5).
    greenbay = load_societies()[0]
    assert co2_text(greenbay) == ("390 t", "our estimate")
    assert co2_text({"units_a_year": None}) == ("Not reported", "")


def test_city_filter_and_escaping():
    assert "Raheja Vistas" in societies_html("Pune")
    assert "Raheja Vistas" not in societies_html("Mumbai")
    assert "<script" not in societies_html("All")


def test_payback_by_hand():
    # SNN Raj Greenbay: Rs 240 lakh / 42.5 lakh a year = 5.65 years.
    assert dict(payback_from_reports())["SNN Raj Greenbay"] == pytest.approx(5.65, abs=0.01)
    assert years_of_money(195, 50, 4) == [-195, -145, -95, -45, 5]  # South City, in lakh: ahead in year 4


def test_reported_payback_beats_our_division():
    years = dict(payback_from_reports())
    assert years["Century Saras"] == 4.5  # their own figure
    assert years["Kalpataru Harmony"] == pytest.approx(2.5)  # Rs 120 lakh / 48 lakh a year


def test_totals_leave_out_warning_stories():
    figures = totals()
    assert figures["societies"] == len([s for s in load_societies() if not s.get("warning")])
    assert figures["kw"] == pytest.approx(sum(s["kw"] for s in load_societies() if not s.get("warning")))


def test_missing_figures_are_left_out_not_invented(monkeypatch):
    # A society whose report gave no cost or subsidy must not show either line.
    bare = dict(load_societies()[0], cost=None, subsidy=None)
    monkeypatch.setattr("frontend.components.society_list.load_societies", lambda: [bare])
    assert "Subsidy" not in societies_html("All") and "Cost" not in societies_html("All")
