"""Run with:  python -m pytest"""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend.numbers import ONLINE_ADDRESS

from backend import money
from backend.flats import biggest_shared_plant_kw, load_flats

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
    app.switch_page(f"frontend/views/{page}.py").run()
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


def test_comparison_page_opens():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.switch_page("frontend/views/compare.py").run()
    assert not app.exception
    assert app.table  # the full audit table is there


def test_monthly_page_opens():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.switch_page("frontend/views/monthly.py").run()
    assert not app.exception
    assert app.title[0].value == "Your month with solar"
    assert len(app.metric) == 3
    assert app.number_input[0].value == 240


def test_styles_and_scripts_survive_the_safety_filter():
    # Streamlit drops a style or script block that has "<" plus a letter inside it.
    folder = Path(__file__).parent.parent / "frontend" / "web"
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


def test_qr_button_at_the_top():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception
    assert any(ONLINE_ADDRESS in code.value for code in app.code)


def test_backend_never_draws_the_page():
    # The split we promise: backend/ has the logic and never imports the frontend or Streamlit.
    for file in (Path(__file__).parent.parent / "backend").glob("*.py"):
        code = file.read_text()
        assert not re.search(r"^(from|import) (frontend|streamlit)", code, re.M), file.name
