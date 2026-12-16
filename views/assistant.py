"""Ask Sabha: the small helper that pops up in the corner of every page."""

import re
import time
from datetime import date
from pathlib import Path

import streamlit as st

from solar import helper
from solar.icons import sabha_link
from solar.keyboard import on_screen_keyboard
from solar.languages import LANGUAGES
from solar.numbers import AI_QUESTIONS_PER_DAY, AI_QUESTIONS_PER_VISIT, AI_SECONDS_BETWEEN
from solar.share import qr_message, qr_picture, wants_qr
from solar.voice import voice_button

SABHA = str(Path(__file__).parent.parent / "solar" / "sabha.svg")
TOPICS = list(dict.fromkeys(group for group, _, _, _ in helper.READY if group))


@st.cache_resource
def ai_count():
    """How many questions the AI has had today, from all visitors together."""
    return {"day": None, "asked": 0}


def ai_keys():
    """The AI keys in .streamlit/secrets.toml. They stay on the server and are never shown."""
    if not st.secrets.load_if_toml_exists():
        return {}
    names = {"claude": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY"}
    return {ai: str(st.secrets[name]).strip() for ai, name in names.items() if st.secrets.get(name)}


def ai_allowed():
    """Stay inside our limits, so one visitor can't use up the AI credit."""
    count = ai_count()
    if count["day"] != date.today():
        count.update(day=date.today(), asked=0)
    if time.monotonic() - st.session_state.get("ai_last", -AI_SECONDS_BETWEEN) < AI_SECONDS_BETWEEN:
        return False
    return st.session_state.ai_asked < AI_QUESTIONS_PER_VISIT and count["asked"] < AI_QUESTIONS_PER_DAY


def answer_with_ai():
    """Show the AI's answer as it arrives. Returns the text, or None if it can't answer."""
    if not ai_allowed():
        return None
    keys = ai_keys()
    if not keys:
        return None
    st.session_state.ai_last = time.monotonic()
    recent = st.session_state.chat[-9:]  # the question and the four exchanges before it
    try:
        text = st.write_stream(helper.ask_ai([{"role": m["role"], "content": m["content"]} for m in recent], keys, st.session_state.language))
    except helper.AIUnavailable:
        return None
    st.session_state.ai_asked += 1
    ai_count()["asked"] += 1
    return text


def bubble(role):
    """One chat bubble. Its key lets the styling colour each side differently."""
    number = st.session_state.bubbles = st.session_state.get("bubbles", 0) + 1
    return st.container(key=f"bubble-{role}-{number}").chat_message(role, avatar=SABHA if role == "assistant" else ":material/person:")


def answer(question, spoken):
    """Answer with the live AI, or else with the closest ready-made answer."""
    st.session_state.chat.append({"role": "user", "content": question})
    bubble("user").markdown(question)
    if wants_qr(question):  # a command, so the AI isn't needed
        reply = qr_message(st.context.url)
        st.session_state.chat.append(reply)
        if spoken:
            st.session_state.speak = {"id": len(st.session_state.chat), "text": "Here is the QR code. Point your phone's camera at it." if "qr" in reply else reply["content"]}
        return
    with bubble("assistant"):
        text, note = answer_with_ai(), "Live AI answer. It can be wrong, so check before you act."
    if not text:
        text, note = helper.ready_answer(question), "From our own facts and sums, not the live AI."
    if not text:
        text, note = helper.NEEDS_AI, ""
    if note and not ai_keys() and st.session_state.language != "English":
        note += " Answers in other languages need the live AI."
    st.session_state.chat.append({"role": "assistant", "content": text, "note": note})
    if spoken:  # asked by voice, so answer by voice (without the ** marks)
        st.session_state.speak = {"id": len(st.session_state.chat), "text": re.sub(r"[*#]", "", text)}


def pick_ready():
    """A ready-made question was clicked: add it and its answer to the chat."""
    question = st.session_state.ready_question
    if question:
        reply = qr_message(st.context.url) if wants_qr(question) else {"role": "assistant", "content": helper.ready_answer(question), "note": "Ready-made answer"}
        st.session_state.chat += [{"role": "user", "content": question}, reply]
    st.session_state.ready_question = None  # so it can be clicked again


def open_or_close():
    st.session_state.assistant_open = not st.session_state.assistant_open


@st.fragment  # a question redraws only the helper, not the page
def assistant():
    st.session_state.setdefault("chat", [])
    st.session_state.setdefault("ai_asked", 0)
    st.session_state.setdefault("assistant_open", False)
    st.session_state.bubbles = 0
    if not st.session_state.assistant_open:
        with st.container(key="assistant-button"):
            st.button("Ask Sabha", on_click=open_or_close, key="assistant-toggle")
        return

    with st.container(key="assistant-panel"):
        with st.container(key="assistant-top", horizontal=True, vertical_alignment="center"):
            st.html(f'<div class="sabha"><img src="{sabha_link()}" alt=""><div><b>Ask Sabha</b><span>Your Sunny Solar Helper</span></div></div>')
            st.button("Close", icon=":material/close:", on_click=open_or_close, key="assistant-toggle")
        started = bool(st.session_state.chat)
        voice, greeting = LANGUAGES[st.session_state.setdefault("language", "English")]
        # The styling in page_frame.html stretches this to fill the pop-up.
        messages = st.container(height=200, border=False, autoscroll=started, key="assistant-messages")
        with messages:
            bubble("assistant").markdown(greeting)
            for number, message in enumerate(st.session_state.chat):
                with bubble(message["role"]):
                    st.markdown(message["content"])
                    if message.get("qr"):  # the picture goes last, because the chat stays scrolled to the end
                        picture = qr_picture(message["qr"])
                        st.download_button("Save the QR code", picture, "solar-sabha-qr.png", "image/png", icon=":material/download:", on_click="ignore", key=f"save-qr-{number}")
                        st.image(picture, width=190, alt=f"QR code that opens {message['qr']}")
                    if message.get("note"):
                        st.caption(message["note"])

        if not (started and st.session_state.chat[-1].get("qr")):  # a QR code needs the room, or a phone can't scan it
            topic = st.segmented_control("Topic", TOPICS, default=TOPICS[0], required=True, key="topic", label_visibility="collapsed")
            # All of a topic's questions at first, then one sliding row to leave room for the chat.
            place = st.container() if started else messages
            place.pills("Ready-made questions", [title for group, title, _, _ in helper.READY if group == topic],
                        key="ready_question", on_change=pick_ready, wrap=not started, label_visibility="collapsed")
        mic, choice = st.columns([1, 1], vertical_alignment="center")
        with mic:
            heard = voice_button(st.session_state.get("speak"), voice)
        choice.selectbox("Language", list(LANGUAGES), key="language", label_visibility="collapsed")
        typed = st.chat_input("Type your question", max_chars=500, submit_mode="disable")
        on_screen_keyboard(st.session_state.language)
        st.caption("May use an AI (Claude or Gemini) and your browser's speech service. Don't share personal details.")
        if heard or typed:
            with messages:
                answer(heard or typed, spoken=bool(heard))
            st.rerun(scope="fragment")
