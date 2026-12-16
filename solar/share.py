"""Sabha's QR command: a code that opens this site on a phone."""

import re
import socket
from io import BytesIO
from urllib.parse import urlsplit

import segno

THIS_COMPUTER = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}
ASKS_FOR_QR = (
    r"\bq\.? ?r\b|\bqrcode|क्यू ?आर|ಕ್ಯೂ ?ಆರ್|ക്യൂ ?ആർ|"
    r"\bopen (?:it |this |the )?(?:site |website |app )?(?:on|in) (?:my |a |the )?(?:phone|mobile)|"
    r"\bshare (?:this |the |your )?(?:site|website|app|link)\b"
)


def wants_qr(question):
    return re.search(ASKS_FOR_QR, question.lower()) is not None


def wifi_address():
    """This computer's address on the Wi-Fi, or None. Nothing is sent: we only ask
    the computer which of its addresses it would use to reach the internet."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("8.8.8.8", 80))
            return probe.getsockname()[0]
        except OSError:
            return None


def phone_address(page_url):
    """(the address a phone can open, does it need the same Wi-Fi?), or (None, True).

    "localhost" means "this very device", so on a phone it would look for the site
    on the phone itself. We swap it for this computer's address on the Wi-Fi.
    """
    parts = urlsplit(page_url or "")
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return None, True
    if parts.hostname not in THIS_COMPUTER:
        home = parts.hostname.startswith(("10.", "192.168.")) or re.match(r"172\.(1[6-9]|2\d|3[01])\.", parts.hostname) is not None
        return f"{parts.scheme}://{parts.netloc}", home
    wifi = wifi_address()
    return (f"http://{wifi}:{parts.port or 80}", True) if wifi else (None, True)


def qr_picture(address):
    """The QR code as a PNG picture, with the white edge that scanners need."""
    picture = BytesIO()
    segno.make(address, error="m", micro=False).save(picture, kind="png", scale=12, border=4, dark="#0B2B28", light="#FFFFFF")
    return picture.getvalue()


def qr_message(page_url):
    """Sabha's whole reply, as a message for the chat."""
    address, same_wifi = phone_address(page_url)
    if not address:
        return {"role": "assistant", "content": "I couldn't find this computer on a Wi-Fi network, so a phone has no way to reach it yet. Connect to Wi-Fi or your phone's hotspot, then ask me again."}
    text = f"Here you go! Point your phone's camera at this code to open Solar Sabha:\n\n{address}"
    if same_wifi:
        text += ("\n\nYour phone must be on the **same Wi-Fi** as this computer. Some college Wi-Fi blocks this, so use your phone's hotspot if it doesn't open. "
                 "The mic and My location need the site to be online first.")
    return {"role": "assistant", "content": text, "qr": address}
