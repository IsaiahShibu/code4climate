"""Turns whatever someone types or pastes into a spot on the map.

It understands any Google Maps link (long, or shared from the app), coordinates,
and a building name or address. No Google key is needed. Typed names are looked
for in India only, or a PIN code can land in another country.
"""

import json
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from backend.mapslink import open_short_link, place_in_link, read_coordinates

ADDRESS_SEARCH = "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"
PLACE_SEARCH = "https://nominatim.openstreetmap.org/search"
PHOTON_SEARCH = "https://photon.komoot.io/api/"
BENGALURU = (12.97, 77.59)  # searches prefer places near here


def get_json(link, values, timeout=10):
    request = Request(f"{link}?{urlencode(values)}", headers={"User-Agent": "SolarSabha-student-project"})
    with urlopen(request, timeout=timeout) as reply:
        return json.load(reply)


def search_openstreetmap(text):
    found = get_json(PLACE_SEARCH, {"q": text, "format": "json", "limit": 3, "countrycodes": "in"})
    return [(float(place["lat"]), float(place["lon"]), place["display_name"], True) for place in found]


def search_photon(text):
    """OpenStreetMap again, but it also finds places when the wording is a bit different."""
    values = {"q": text, "limit": 5, "lat": BENGALURU[0], "lon": BENGALURU[1]}
    places = []
    for feature in get_json(PHOTON_SEARCH, values)["features"]:
        about, (lon, lat) = feature["properties"], feature["geometry"]["coordinates"]
        if about.get("countrycode") != "IN" or not about.get("name"):
            continue
        parts = [about["name"], about.get("street"), about.get("district"), about.get("city")]
        places.append((lat, lon, ", ".join(part for part in parts if part), True))
    return places


def search_esri(text):
    values = {"singleLine": text, "f": "json", "maxLocations": 3, "outFields": "Addr_type", "location": f"{BENGALURU[1]},{BENGALURU[0]}", "countryCode": "IND"}
    places = []
    for found in get_json(ADDRESS_SEARCH, values)["candidates"]:
        exact = found["attributes"]["Addr_type"] in ("PointAddress", "StreetAddress", "Subaddress", "POI")
        if found["score"] >= 75:
            places.append((found["location"]["y"], found["location"]["x"], found["address"], exact))
    return places


def words_in(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


COMMON_WORDS = {"bangalore", "bengaluru", "india", "karnataka", "road", "street", "cross", "main", "near",
                "apartment", "apartments", "society", "layout", "phase", "block", "flat", "building"}


def looks_like(typed, name):
    """Do the telling words appear in the name? Three or more words may miss one.
    The first four letters are enough, so a wrong ending still counts."""
    words = set(re.findall(r"[a-z]{3,}", typed.lower())) - COMMON_WORDS
    found = [word for word in words if word[:4] in name.lower()]
    return len(found) >= len(words) - (len(words) > 2)


def best_first(places, typed):
    """Exact places first, then the ones whose name has more of the typed words.
    Two results less than about 100 m apart are the same place."""
    wanted = words_in(typed)
    ordered = sorted(places, key=lambda place: (not place[3], -len(wanted & words_in(place[2]))))
    kept = []
    for place in ordered:
        if all(abs(place[0] - other[0]) + abs(place[1] - other[1]) > 0.001 for other in kept):
            kept.append(place)
    return kept[:6]


def find_places(text):
    """Every likely match, best first, each (latitude, longitude, name, is it exact?).

    The text can be a Google Maps link, coordinates, or a name or address.
    """
    text = text.strip()[:600]
    name = text
    if "://" in text or "goo.gl" in text:
        name = open_short_link(text if "://" in text else f"https://{text}") or place_in_link(text)
    spot = read_coordinates(name)
    if spot:
        return [(*spot, "the spot you picked", True)]
    if len(name) < 3 or "://" in name:
        return []
    places = []
    for search in (search_openstreetmap, search_photon, search_esri):
        try:
            places += search(name)
        except (OSError, ValueError, LookupError, TypeError):
            continue
    return best_first([place for place in places if looks_like(name, place[2])], name)


def find_place(text):
    """The best match only, or None."""
    places = find_places(text)
    return places[0] if places else None
