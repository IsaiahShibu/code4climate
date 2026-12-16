import pytest

from solar.societies import co2_text, load_societies, payback_from_reports, societies_html, years_of_money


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
