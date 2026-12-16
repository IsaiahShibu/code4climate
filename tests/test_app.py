"""Run with:  python -m pytest"""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from solar import money
from solar.scene3d import panels_on_roof, scene_html
from solar.flats import biggest_shared_plant_kw, load_flats

PAGES = ["home"]


def test_there_are_20_different_flats():
    flats = load_flats()
    assert len(flats) == 20
    assert flats["flat"].is_unique


def test_demo_plant_is_within_the_legal_limit():
    assert 5 <= 30 <= biggest_shared_plant_kw(load_flats())


@pytest.mark.parametrize("page", PAGES)
def test_page_opens_without_errors(page):
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.switch_page(f"views/{page}.py").run()
    assert not app.exception
    assert len(app.title) == 1


def test_saving_worked_by_hand():
    # 12 kW makes 1,519.11 units a month. The flats use 1,000, so 519.11 are sold.
    # (1000 x ₹5.80 + 519.11 x ₹2.31) x 12 = ₹83,989.73.
    assert money.building_saving(1000, 12) == pytest.approx(83_989.73)


def test_parking_worked_by_hand():
    # 20 bays x 12.5 m2 = 250 m2, and 10 m2 makes one kW.
    assert money.parking_kw(20) == 25


def test_page_welcomes_you():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert "Welcome to SolarSabha" in app.title[0].value


def test_panels_cover_every_sunny_square_once():
    # 31 kW fit, at 10 m2 each, so between 310 and 319 one-metre squares.
    squares = sum(long for _, _, long in panels_on_roof())
    assert 310 <= squares < 320
    page = scene_html()
    assert "__DATA__" not in page and "__IMPORTS__" not in page
    assert "cdn.jsdelivr.net" not in page  # the 3D view must work without Wi-Fi


def test_comparison_page_opens():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.switch_page("views/compare.py").run()
    assert not app.exception
    assert app.table  # the full audit table is there


def test_monthly_page_opens():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.switch_page("views/monthly.py").run()
    assert not app.exception
    assert app.title[0].value == "Your month with solar"
    assert len(app.metric) == 3
    assert app.number_input[0].value == 240


def test_styles_and_scripts_survive_the_safety_filter():
    # Streamlit drops a style or script block that has "<" plus a letter inside it.
    folder = Path(__file__).parent.parent / "solar"
    page = (folder / "page_frame.html").read_text()
    styles = page.split("<style>")[1].split("</style>")[0]
    script = page.split("<script>")[1].split("</script>")[0] + (folder / "feedback.js").read_text()
    assert not re.search(r"<[/a-zA-Z]", styles)
    assert not re.search(r"<[/a-zA-Z]", script)


def test_streamlit_accepts_our_theme():
    # One bad line in config.toml makes Streamlit drop every colour and font.
    from streamlit import config
    from streamlit.proto.NewSession_pb2 import CustomThemeConfig
    from streamlit.runtime.theme_util import parse_fonts_with_source

    theme = parse_fonts_with_source(CustomThemeConfig(), config.get_option("theme.font"), None, None, "theme")
    assert "Anek Latin" in theme.body_font
