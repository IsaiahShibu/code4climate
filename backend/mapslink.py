"""Opens the short links that the Google Maps app shares, such as maps.app.goo.gl/...

A browser page isn't allowed to do this, so Python does it. We only read where
the short link points to. We don't load the Google page.
"""

import http.client
import re
from functools import lru_cache
from urllib.parse import parse_qs, unquote_plus, urlsplit

SHORT_HOSTS = {"maps.app.goo.gl", "goo.gl"}


def read_coordinates(text):
    """(latitude, longitude) if the text holds sensible ones, else None."""
    found = re.search(r"(-?\d{1,2}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)\s*$", text.strip())
    if not found or "." not in found[0]:
        return None
    latitude, longitude = float(found[1]), float(found[2])
    return (latitude, longitude) if abs(latitude) <= 80 and abs(longitude) <= 180 else None


def place_in_link(link):
    """The "lat, lon" or place name inside a long Google Maps link, or ""."""
    link = unquote_plus(link)
    for pattern in [r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)", r"(-?\d{1,2}\.\d+),\s*\+?(-?\d{1,3}\.\d+)"]:
        found = re.search(pattern, link)
        if found:
            return f"{found[1]}, {found[2]}"
    name = re.search(r"/maps/place/([^/@?]+)", link)
    return name[1] if name else parse_qs(urlsplit(link).query).get("q", [""])[0]


@lru_cache(maxsize=100)  # the page redraws often; open each link only once
def open_short_link(text):
    """What a short link points to: "lat, lon", a place name, or "" if it fails.

    Only Google's two short-link sites are ever contacted.
    """
    found = re.search(r"https?://\S{1,300}", str(text)[:600])
    parts = urlsplit(found[0]) if found else None
    if not parts or parts.hostname not in SHORT_HOSTS:
        return ""
    try:
        connection = http.client.HTTPSConnection(parts.hostname, timeout=8)
        path = parts.path + (f"?{parts.query}" if parts.query else "")
        connection.request("GET", path, headers={"User-Agent": "SolarSabha-student-project"})
        target = connection.getresponse().getheader("Location") or ""
        connection.close()
    except (OSError, http.client.HTTPException, ValueError):
        return ""
    return place_in_link(target)
