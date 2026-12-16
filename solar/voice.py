"""The microphone button. The listening and speaking part is in voice.js."""

from pathlib import Path

import streamlit as st

_VOICE = st.components.v2.component(
    "solar_voice",
    html="""
<div class="row">
  <button aria-label="Ask by voice" title="Ask by voice">
    <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.9V21h2v-3.1A7 7 0 0 0 19 11z"/></svg>
  </button>
  <div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
  <div class="note" role="status"></div>
  <select aria-label="Language you speak">
    <option value="en-IN">English</option><option value="kn-IN">ಕನ್ನಡ</option><option value="hi-IN">हिन्दी</option>
  </select>
</div>
""",
    css="""
.row { display: flex; align-items: center; gap: 10px; font: 14px system-ui; color: #F4FBF9; }
button { flex: none; width: 44px; height: 44px; border: 0; border-radius: 50%; cursor: pointer; background: linear-gradient(135deg, #FBBF24, #FB7185); color: #0B2B28;
         display: grid; place-items: center; }
button.on { background: #DC2626; color: #fff; animation: pulse 1.1s ease-out infinite; }
@keyframes pulse { from { box-shadow: 0 0 0 0 rgba(220,38,38,.5); } to { box-shadow: 0 0 0 14px rgba(220,38,38,0); } }
.note { flex: 1; min-width: 0; }
.note:empty::before { content: "Tap and speak"; color: #B9D3CD; }
select { border: 1px solid #C9C5B8; border-radius: 8px; padding: 6px; background: #0B2B28; color: inherit; font: inherit; }
.bars { display: none; align-items: center; gap: 3px; height: 26px; }
.row.live .bars { display: flex; }
.bars i { width: 4px; height: 100%; border-radius: 4px; background: #22D3EE; animation: dance 0.8s ease-in-out infinite alternate; }
.bars i:nth-child(2) { background: #34D399; animation-delay: -0.5s; } .bars i:nth-child(3) { background: #FBBF24; animation-delay: -0.2s; }
.bars i:nth-child(4) { background: #FB7185; animation-delay: -0.7s; } .bars i:nth-child(5) { background: #A78BFA; animation-delay: -0.35s; }
@keyframes dance { from { transform: scaleY(0.2); } to { transform: scaleY(1); } }
@media (prefers-reduced-motion: reduce) { button.on, .bars i { animation: none; } }
""",
    js=(Path(__file__).parent / "voice.js").read_text(),
)


def voice_button(speak=None):
    """Show the mic. Returns the words just spoken, or None.

    `speak` is {"id": number, "text": words} to read aloud. Each id is read once.
    """
    return _VOICE(key="voice", data={"speak": speak}, on_heard_change=lambda: None).heard
