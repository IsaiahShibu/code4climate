import pytest
from streamlit.testing.v1 import AppTest

from solar import share


@pytest.mark.parametrize("asked", ["generate a qr", "QR code please", "make a qr code for my phone", "q r code", "qrcode", "क्यूआर कोड", "open this site on my phone", "share this website"])
def test_command_is_understood(asked):
    assert share.wants_qr(asked)


@pytest.mark.parametrize("asked", ["how does solar work", "can solar charge my phone", "share the cost equally", "square feet needed"])
def test_other_questions_are_left_alone(asked):
    assert not share.wants_qr(asked)


def test_localhost_becomes_the_wifi_address(monkeypatch):
    monkeypatch.setattr(share, "wifi_address", lambda: "192.168.1.5")
    assert share.phone_address("http://localhost:8501/cleaning?cleaned=2026-12-01") == ("http://192.168.1.5:8501", True)
    assert share.phone_address("http://192.168.1.5:8501/") == ("http://192.168.1.5:8501", True)


def test_an_online_site_is_used_as_it_is():
    assert share.phone_address("https://solarsabha.streamlit.app/compare") == ("https://solarsabha.streamlit.app", False)
    assert "same Wi-Fi" not in share.qr_message("https://solarsabha.streamlit.app/")["content"]


def test_no_wifi_and_odd_addresses(monkeypatch):
    monkeypatch.setattr(share, "wifi_address", lambda: None)
    assert "qr" not in share.qr_message("http://localhost:8501/")
    assert share.phone_address("javascript:alert(1)") == (None, True)
    assert share.phone_address(None) == (None, True)


def test_sabha_draws_the_code(monkeypatch):
    monkeypatch.setattr("views.assistant.qr_message", lambda url: share.qr_message("https://example.org/"))
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.chat_input[0].set_value("generate a qr").run()
    assert not app.exception
    assert "https://example.org" in app.chat_message[-1].markdown[0].value
    assert share.qr_picture("https://example.org").startswith(b"\x89PNG")
