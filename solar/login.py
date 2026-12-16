"""Who is allowed to do what.

- Each flat has a 6-digit code. It is needed to vote for that flat.
- The committee has a password. It is needed to see the codes and clear votes.

The codes are not stored anywhere. They are worked out from a secret key, so the
same flat always gets the same code, but nobody can work it out without the key.
The key and password live in .streamlit/secrets.toml, which never goes on GitHub.
"""

import hashlib
import hmac
import time

import streamlit as st

from solar.database import open_database

MAX_WRONG_TRIES = 5
WAIT_SECONDS = 60


def login_is_set_up():
    try:
        return bool(st.secrets["committee_password"]) and bool(st.secrets["code_key"])
    except (KeyError, FileNotFoundError):
        return False


def flat_code(flat):
    """Mix the secret key with the flat number, and keep 6 digits of the result."""
    mixed = hmac.new(st.secrets["code_key"].encode(), flat.encode(), hashlib.sha256)
    return f"{int(mixed.hexdigest(), 16) % 1_000_000:06d}"


def check_flat(flat, typed):
    return _check(f"flat {flat}", typed, flat_code(flat))


def check_committee(typed):
    return _check("committee", typed, st.secrets["committee_password"])


def _check(who, typed, correct):
    """Returns "ok", "wrong", or "wait" after too many wrong tries."""
    now = time.time()
    database = open_database()
    with database:
        recent = database.execute(
            "SELECT COUNT(*) FROM wrong_tries WHERE who = ? AND at > ?",
            (who, now - WAIT_SECONDS),
        ).fetchone()[0]
        if recent >= MAX_WRONG_TRIES:
            answer = "wait"
        elif hmac.compare_digest(typed.strip().encode(), correct.encode()):
            database.execute("DELETE FROM wrong_tries WHERE who = ?", (who,))
            answer = "ok"
        else:
            database.execute("INSERT INTO wrong_tries VALUES (?, ?)", (who, now))
            answer = "wrong"
    database.close()
    return answer


def show_login_problem(answer, thing):
    if answer == "wait":
        st.error(f"Too many wrong tries. Wait {WAIT_SECONDS} seconds and try again.")
    else:
        st.error(f"That {thing} isn't right. Check it and try again.")


def stop_if_not_set_up():
    if not login_is_set_up():
        st.error("The login isn't set up yet. Stop the app, run `python3 setup_login.py`, then start it again.")
        st.stop()
