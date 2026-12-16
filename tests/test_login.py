import pytest
from streamlit.testing.v1 import AppTest

from solar import login
from solar.flats import load_flats
from solar.votes import load_votes, save_vote

SECRETS = {"committee_password": "test-password", "code_key": "test-key"}


@pytest.fixture(autouse=True)
def test_secrets(monkeypatch):
    monkeypatch.setattr(login.st, "secrets", SECRETS)


def open_page(page):
    app = AppTest.from_file("../app.py").run()
    return app.switch_page(f"views/{page}.py").run()


def press(app, label):
    return next(b for b in app.button if b.label == label).click().run()


def sign_in(app, flat, code):
    app.selectbox[0].set_value(flat)
    app.text_input[0].set_value(code)
    return press(app, "Sign in")


def test_every_flat_has_a_different_6_digit_code():
    codes = [login.flat_code(flat) for flat in load_flats()["flat"]]
    assert all(len(code) == 6 and code.isdigit() for code in codes)
    assert len(set(codes)) == 20


def test_changing_the_key_changes_the_codes(monkeypatch):
    before = login.flat_code("101")
    monkeypatch.setitem(SECRETS, "code_key", "another-key")
    assert login.flat_code("101") != before


def test_one_flats_code_does_not_open_another_flat():
    assert login.check_flat("101", login.flat_code("101")) == "ok"
    assert login.check_flat("102", login.flat_code("101")) == "wrong"


def test_five_wrong_tries_means_a_wait(monkeypatch):
    for _ in range(5):
        assert login.check_flat("101", "nope") == "wrong"
    assert login.check_flat("101", login.flat_code("101")) == "wait"
    assert login.check_flat("102", login.flat_code("102")) == "ok"

    later = login.time.time() + 61
    monkeypatch.setattr(login.time, "time", lambda: later)
    assert login.check_flat("101", login.flat_code("101")) == "ok"


def test_signing_in_and_voting():
    app = open_page("vote")
    assert not app.radio  # no voting before signing in

    sign_in(app, "404", "000000")
    assert "isn't right" in app.error[0].value
    assert not app.radio

    sign_in(app, "404", login.flat_code("404"))
    press(app, "Save vote")
    assert "Pick an answer" in app.error[0].value
    for radio, answer in zip(app.radio, ["No", "OK", "Happy", "OK"]):
        radio.set_value(answer)
    press(app, "Save vote")
    assert set(load_votes(30)["flat"]) == {"404"}

    app.switch_page("views/result.py").run()
    assert not app.exception
    assert app.metric[0].value == "By electricity use"
    assert app.metric[1].value == "1 of 20"

    press(app, "Sign out")
    app.switch_page("views/vote.py").run()
    assert not app.radio


def test_only_the_committee_sees_codes_and_clears_votes():
    save_vote(30, "101", {"Equal": "No"})
    app = open_page("committee")
    assert not app.dataframe

    app.text_input[0].set_value("wrong")
    press(app, "Sign in")
    assert not app.dataframe

    app.text_input[0].set_value("test-password")
    press(app, "Sign in")
    assert len(app.dataframe) == 1
    press(app, "Delete these votes")
    assert load_votes(30).empty


def test_app_explains_itself_when_login_is_not_set_up(monkeypatch):
    monkeypatch.setattr(login.st, "secrets", {})
    app = open_page("vote")
    assert "setup_login.py" in app.error[0].value
