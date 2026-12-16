"""Run with:  python -m pytest"""

import pytest
from streamlit.testing.v1 import AppTest

from solar.flats import biggest_shared_plant_kw, load_flats

PAGES = ["roof", "money", "split", "vote", "result", "committee"]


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
    app.slider[0].set_value(40).run()
    app.switch_page("views/money.py").run()
    assert "40 kW" in app.markdown[0].value or any("40 kW" in m.value for m in app.markdown)
    app.switch_page("views/roof.py").run()
    assert app.slider[0].value == 40


def test_every_click_on_a_split_counts():
    """It used to ignore every second click."""
    app = AppTest.from_file("../app.py").run()
    app.switch_page("views/split.py").run()
    for name in ["By flat size", "By electricity use", "Equal", "By electricity use"]:
        app.radio[0].set_value(name).run()
        assert app.radio[0].value == name
        assert app.session_state["split_name"] == name
