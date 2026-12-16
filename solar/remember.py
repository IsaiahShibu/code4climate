"""Keeps a page's choice when you visit another page and come back.

Streamlit forgets a slider or button when its page closes. So we keep our own
copy under `name`, and put it back each time the page opens.
"""

import streamlit as st


def _save_copy(name):
    st.session_state[name] = st.session_state[f"{name}_widget"]


def remember(name, default=None):
    """Extra settings to pass to a widget, such as st.slider(..., **remember("plant_kw"))."""
    st.session_state.setdefault(name, default)
    st.session_state[f"{name}_widget"] = st.session_state[name]
    return {"key": f"{name}_widget", "on_change": _save_copy, "args": (name,)}
