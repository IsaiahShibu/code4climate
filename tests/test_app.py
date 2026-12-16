"""Run with:  python -m pytest"""

import pytest
from streamlit.testing.v1 import AppTest

from solar import money
from solar.split import SPLITS
from solar.flats import biggest_shared_plant_kw, load_flats

PAGES = ["why", "roof", "money", "split", "vote", "result", "committee"]


def test_there_are_20_different_flats():
    flats = load_flats()
    assert len(flats) == 20
    assert flats["flat"].is_unique


def test_demo_plant_is_within_the_legal_limit():
    assert 5 <= 30 <= biggest_shared_plant_kw(load_flats())


@pytest.mark.parametrize("page", PAGES)
def test_page_opens_without_errors(page):
    app = AppTest.from_file("../app.py").run()
    app.switch_page(f"views/{page}.py").run()
    assert not app.exception
    assert len(app.title) == 1


def test_plant_size_is_remembered_on_other_pages():
    app = AppTest.from_file("../app.py").run()
    app.switch_page("views/roof.py").run()
    app.slider[0].set_value(20).run()
    app.switch_page("views/money.py").run()
    assert any("20 kW" in m.value for m in app.markdown)
    app.switch_page("views/roof.py").run()
    assert app.slider[0].value == 20


def test_every_click_on_a_split_counts():
    """It used to ignore every second click."""
    app = AppTest.from_file("../app.py").run()
    app.switch_page("views/split.py").run()
    for name in ["By flat size", "By electricity use", "Equal", "By electricity use"]:
        app.radio[0].set_value(name).run()
        assert app.radio[0].value == name
        assert app.session_state["split_name"] == name


def test_why_solar_opens_first_and_shows_a_flat():
    app = AppTest.from_file("../app.py").run()
    assert app.title[0].value == "Why solar?"
    app.selectbox[0].set_value("404").run()
    table = app.dataframe[0].value
    assert list(table["Split"]) == list(SPLITS)
    assert "Never" not in list(table["Pays back in"])
    assert not app.error


def test_why_solar_says_when_it_never_pays_back(monkeypatch):
    # With almost worthless electricity, nothing can earn its cost back.
    monkeypatch.setattr(money, "RETAIL_RATE", 0.01)
    monkeypatch.setattr(money, "SURPLUS_RATE", 0.01)
    app = AppTest.from_file("../app.py").run()
    assert set(app.dataframe[0].value["Pays back in"]) == {"Never"}
    assert len(app.error) == 2  # one for the building, one for the flat
