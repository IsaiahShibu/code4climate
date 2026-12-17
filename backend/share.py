"""Ways out of the site: a QR code for phones, and an email for feedback."""

import re
from io import BytesIO
from urllib.parse import urlencode

import segno

from backend.numbers import ONLINE_ADDRESS

ASKS_FOR_QR = (
    r"\bq\.? ?r\b|\bqrcode|क्यू ?आर|ಕ್ಯೂ ?ಆರ್|ക്യൂ ?ആർ|"
    r"\bopen (?:it |this |the )?(?:site |website |app )?(?:on|in) (?:my |a |the )?(?:phone|mobile)|"
    r"\bshare (?:this |the |your )?(?:site|website|app|link)\b"
)


FEEDBACK_EMAIL = "solarsabha@gmail.com"
FEEDBACK_BODY = """Hi Team SolarSabha! 👋

I just tried your website and here's my feedback:

⭐ My rating (out of 5):
👍 What I liked:
🔧 What could be better:
🏢 Would I show this to my apartment? (Yes / No / Maybe):
"""


def feedback_link():
    """Opens Gmail with a new message to us, already addressed and laid out."""
    return "https://mail.google.com/mail/?" + urlencode({"view": "cm", "fs": "1", "to": FEEDBACK_EMAIL, "su": "SolarSabha feedback", "body": FEEDBACK_BODY})


def wants_qr(question):
    return re.search(ASKS_FOR_QR, question.lower()) is not None


def qr_picture(address=ONLINE_ADDRESS):
    """The QR code as a PNG picture, with the white edge that scanners need."""
    picture = BytesIO()
    segno.make(address, error="m", micro=False).save(picture, kind="png", scale=12, border=4, dark="#0B2B28", light="#FFFFFF")
    return picture.getvalue()


def qr_message():
    """Sabha's whole reply, as a message for the chat."""
    text = f"Here you go! Point your phone's camera at this code to open Solar Sabha. It works on mobile data or any Wi-Fi:\n\n{ONLINE_ADDRESS}"
    return {"role": "assistant", "content": text, "qr": ONLINE_ADDRESS}
