import json

import httpx2
import pytest
from streamlit.testing.v1 import AppTest

from solar import helper
from solar.languages import LANGUAGES


def test_every_ready_question_finds_its_own_answer():
    for _, question, _, answer in helper.READY:
        assert helper.ready_answer(question) == answer


def test_people_can_use_their_own_words():
    assert "dust" in helper.ready_answer("why did my solar output dropped this month")
    assert "battery" in helper.ready_answer("there was a power cut and solar stopped")
    assert "two-way meter" in helper.ready_answer("what is net metering in bangalore?")
    assert "arrester" in helper.ready_answer("is it dangerous when lightning comes")
    assert helper.ready_answer("who won the cricket match") is None


def test_the_ai_gets_our_numbers():
    assert "Rs 5.80 a unit" in helper.facts()
    assert "Jul 96" in helper.facts()


def test_a_wrong_key_is_reported_calmly(monkeypatch):
    def refuse(self, request, **kwargs):
        return httpx2.Response(401, json={"type": "error", "error": {"type": "authentication_error", "message": "bad key"}}, request=request)

    monkeypatch.setattr(httpx2.Client, "send", refuse)  # never call the real service
    with pytest.raises(helper.AIUnavailable):
        list(helper.ask_ai([{"role": "user", "content": "Hi"}], {"claude": "made-up"}))


def test_chat_answers_a_typed_question_without_the_ai(monkeypatch):
    def no_ai(*_):
        raise helper.AIUnavailable("no key")
        yield

    monkeypatch.setattr(helper, "ask_ai", no_ai)
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.chat_input[0].set_value("will my roof leak?").run()
    assert not app.exception
    assert "waterproofing" in app.chat_message[-1].markdown[0].value


def test_chat_shows_the_ai_answer(monkeypatch):
    monkeypatch.setattr("views.assistant.ai_keys", lambda: {"gemini": "pretend"})
    monkeypatch.setattr(helper, "ask_ai", lambda *_: iter(["Hello ", "there"]))
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.chat_input[0].set_value("something new").run()
    assert not app.exception
    assert app.chat_message[-1].markdown[0].value == "Hello there"


@pytest.mark.parametrize("page", ["home", "compare", "monthly"])
def test_helper_is_on_every_page_and_starts_closed(page):
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.switch_page(f"views/{page}.py").run()
    assert not app.chat_input
    app.button(key="assistant-toggle").click().run()
    assert not app.exception
    assert len(app.chat_input) == 1


def test_ready_question_adds_its_answer():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.segmented_control(key="topic").set_value("Problems").run()
    app.pills(key="ready_question").set_value("Will the roof leak?").run()
    assert "waterproofing" in app.chat_message[-1].markdown[0].value


def test_everyday_mixed_words():
    assert "battery" in helper.ready_answer("current illa, solar yake work agtilla")
    assert "top floor" in next(q for _, q, _, a in helper.READY if a == helper.ready_answer("top floor uncle is not agreeing")).lower()


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_every_language_opens_with_its_own_greeting(language):
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.selectbox(key="language").set_value(language).run()
    assert not app.exception
    assert app.chat_message[0].markdown[0].value == LANGUAGES[language][1]


class FakeReply:
    """Pretends to be Google's answer, so no real request is made."""

    def __init__(self, *pieces):
        self.lines = [b"data: " + json.dumps({"candidates": [{"content": {"parts": [{"text": piece}]}}]}).encode() + b"\r\n" for piece in pieces]

    def __enter__(self):
        return iter([b"\r\n", *self.lines])

    def __exit__(self, *_):
        return False


def test_gemini_gets_the_chat_and_streams_back(monkeypatch):
    sent = {}

    def fake(request, timeout):
        sent.update(link=request.full_url, key=request.headers["X-goog-api-key"], body=json.loads(request.data))
        return FakeReply("Namaste, ", "![x](http://bad) ok")

    monkeypatch.setattr(helper, "urlopen", fake)
    chat = [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello"}, {"role": "user", "content": "EMI?"}]
    answer = "".join(helper.ask_ai(chat, {"gemini": "pretend"}, "Hindi"))
    assert answer == "Namaste, [x](http://bad) ok"  # pictures are turned into plain links
    assert sent["link"].startswith("https://generativelanguage.googleapis.com/")
    assert "pretend" not in sent["link"]  # the key travels in a header, never in the address
    assert [c["role"] for c in sent["body"]["contents"]] == ["user", "model", "user"]
    assert "Hindi" in sent["body"]["systemInstruction"]["parts"][0]["text"]


def test_gemini_problems_are_reported_calmly(monkeypatch):
    def fail(*_, **__):
        raise OSError("429 over the free limit")

    monkeypatch.setattr(helper, "urlopen", fail)
    with pytest.raises(helper.AIUnavailable):
        list(helper.ask_ai([{"role": "user", "content": "Hi"}], {"gemini": "pretend"}))
    with pytest.raises(helper.AIUnavailable):
        list(helper.ask_ai([{"role": "user", "content": "Hi"}], {}))


def test_an_odd_question_without_ai_still_gets_something_useful():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    app.button(key="assistant-toggle").click().run()
    app.chat_input[0].set_value("write a poem about mangoes").run()
    assert "Work out a plan" in app.chat_message[-1].markdown[0].value
