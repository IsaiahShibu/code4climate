import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from solar.flats import load_flats
from solar.split import SPLITS, agreement_percentages, split_results
from solar.votes import clear_votes, count_votes, load_votes, pick_winner, save_vote

NAMES = list(SPLITS)


def test_voting_twice_replaces_the_first_vote():
    save_vote(30, "101", dict.fromkeys(NAMES, "No"))
    save_vote(30, "101", dict.fromkeys(NAMES, "Happy"))
    votes = load_votes(30)
    assert len(votes) == len(NAMES)
    assert set(votes["choice"]) == {"Happy"}


def test_each_plant_size_has_its_own_votes():
    save_vote(30, "101", {"Equal": "No"})
    save_vote(40, "101", {"Equal": "Happy"})
    clear_votes(30)
    assert load_votes(30).empty
    assert len(load_votes(40)) == 1


def table(rows):
    return pd.DataFrame(rows, index=["A", "B"], columns=["Happy", "OK", "No"])


def test_winner_rules():
    same = {"A": 1, "B": 1}
    # B has fewer No votes, even though A has more Happy votes
    assert pick_winner(table([[8, 0, 2], [1, 8, 1]]), same) == "B"
    # Same No votes, so most Happy wins
    assert pick_winner(table([[5, 4, 1], [6, 3, 1]]), same) == "B"
    # Same votes, so the bigger saving wins
    assert pick_winner(table([[5, 4, 1], [5, 4, 1]]), {"A": 1, "B": 2}) == "B"


def test_count_votes():
    save_vote(30, "101", {"Equal": "No"})
    save_vote(30, "102", {"Equal": "Happy"})
    counts = count_votes(load_votes(30), NAMES)
    assert list(counts.loc["Equal"]) == [1, 0, 1]


@pytest.mark.parametrize("name", NAMES)
def test_agreement_adds_up_to_exactly_100(name):
    percentages = agreement_percentages(split_results(load_flats(), 30, name)["share"])
    assert sum(round(p * 100) for p in percentages) == 10_000


def test_voting_in_the_app_shows_up_on_the_result_page():
    app = AppTest.from_file("../app.py").run()
    app.switch_page("views/vote.py").run()
    app.selectbox[0].set_value("404").run()

    app.button[0].click().run()
    assert "Pick an answer" in app.error[0].value
    assert load_votes(30).empty

    for radio, answer in zip(app.radio, ["No", "OK", "Happy"]):
        radio.set_value(answer)
    app.button[0].click().run()
    assert app.success

    app.switch_page("views/result.py").run()
    assert not app.exception
    assert app.metric[0].value == "By electricity use"
    assert app.metric[1].value == "1 of 20"


def test_link_can_set_the_plant_size():
    app = AppTest.from_file("../app.py")
    app.query_params["kw"] = "45"
    app.run()
    assert app.session_state["plant_kw"] == 45

    silly = AppTest.from_file("../app.py")
    silly.query_params["kw"] = "9999"
    silly.run()
    assert silly.session_state["plant_kw"] == 69
