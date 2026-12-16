"""Run with:  python -m pytest"""

import pytest
from streamlit.testing.v1 import AppTest

import calculator as c
from votes import load_votes, save_vote


@pytest.fixture(autouse=True)
def separate_votes_file(tmp_path, monkeypatch):
    """Tests use their own votes file, so they never touch real votes."""
    monkeypatch.setenv("VOTES_FILE", str(tmp_path / "votes.db"))


def open_page(page):
    app = AppTest.from_file("../app.py").run()
    return app.switch_page(f"views/{page}.py").run()


def press(app, label):
    return next(b for b in app.button if b.label == label).click().run()


def test_century_saras_by_hand():
    kw = c.plant_size(5400, 8122)
    assert kw == 50  # 5,400 / 108. The building could use up to 69.6 kW
    assert c.cost_after_subsidy(kw, 128) == 22_25_000  # 50 x 62,500 - 50 x 18,000
    assert c.saving_per_month(kw) == pytest.approx(33_833, abs=1)  # 50 x 1,400 x 5.80 / 12


def test_plant_is_never_bigger_than_the_building_needs():
    assert c.plant_size(1_000_000, 1400) == 12  # 1,400 x 12 / 1,400


def test_subsidy_stops_at_3_kw_per_flat():
    assert c.cost_after_subsidy(50, 10) == 50 * 62_500 - 30 * 18_000


def test_years_to_earn_back():
    assert c.years_to_earn_back([-100, -50, 0, 50]) == 2
    assert c.years_to_earn_back([-100, -60, 20]) == 1.75
    assert c.years_to_earn_back([-100, -90, -80]) is None


@pytest.mark.parametrize("by_size", [True, False])
def test_shares_add_up_to_the_whole_cost(by_size):
    counts, sizes = [32, 64, 32], [650, 1100, 1550]
    each = c.share_out(22_25_000, counts, sizes, by_size)
    assert sum(n * amount for n, amount in zip(counts, each)) == pytest.approx(22_25_000)


@pytest.mark.parametrize("page", ["story", "apartment", "sharing", "vote"])
def test_page_opens(page):
    app = open_page(page)
    assert not app.exception
    assert len(app.title) == 1
    assert not app.warning  # Streamlit shows its own problems as warnings


def test_numbers_are_remembered_on_the_next_page():
    app = open_page("apartment")
    app.number_input(key="roof").set_value(2700).run()
    app.switch_page("views/sharing.py").run()
    assert "₹11.12 lakh" in " ".join(m.value for m in app.markdown)
    app.switch_page("views/apartment.py").run()
    assert app.number_input(key="roof").value == 2700


def test_website_says_when_solar_is_not_worth_it():
    app = open_page("apartment")
    app.number_input(key="bill").set_value(1000).run()
    assert "Not worth it" in app.error[0].value


def test_voting():
    app = open_page("vote")
    press(app, "Save my vote")
    assert "Answer every question" in app.error[0].value
    app.number_input[0].set_value(7)
    app.radio[0].set_value("Not yet").run()
    app.radio[1].set_value("It costs too much")
    app.radio[2].set_value("By flat size")
    press(app, "Save my vote")
    assert len(load_votes()) == 1
    save_vote(7, "Yes, let's do it", None, "By flat size")  # voting again replaces it
    assert list(load_votes()["choice"]) == ["Yes, let's do it"]
