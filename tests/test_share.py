import pytest
from streamlit.testing.v1 import AppTest

from backend import share
from backend.numbers import ONLINE_ADDRESS


@pytest.mark.parametrize("asked", ["generate a qr", "QR code please", "make a qr code for my phone", "q r code", "qrcode", "क्यूआर कोड", "open this site on my phone", "share this website"])
def test_command_is_understood(asked):
    assert share.wants_qr(asked)


@pytest.mark.parametrize("asked", ["how does solar work", "can solar charge my phone", "share the cost equally", "square feet needed"])
def test_other_questions_are_left_alone(asked):
    assert not share.wants_qr(asked)


def test_the_code_opens_the_online_site_from_anywhere():
    reply = share.qr_message()
    assert reply["qr"] == ONLINE_ADDRESS and ONLINE_ADDRESS.startswith("https://")
    assert "localhost" not in reply["content"] and share.qr_picture().startswith(b"\x89PNG")


def test_sabha_draws_the_code():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.chat_input[0].set_value("generate a qr").run()
    assert not app.exception
    assert ONLINE_ADDRESS in app.chat_message[-1].markdown[0].value


def test_feedback_opens_gmail_addressed_to_us():
    from urllib.parse import parse_qs, urlsplit

    from backend.share import feedback_link

    link = feedback_link()
    assert link.startswith("https://mail.google.com/mail/?view=cm")
    assert "to=solarsabha%40gmail.com" in link
    body = parse_qs(urlsplit(link).query)["body"][0]
    assert body.startswith("Hi Team SolarSabha!") and "(Yes / No / Maybe):" in body
