"""Turns whatever someone types or pastes into a spot on the map.

It understands any Google Maps link (long, or shared from the app), coordinates,
and a building name or address. No Google key is needed. Typed names are looked
for in India only, or a PIN code can land in another country.
"""

import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from backend.mapslink import open_short_link, place_in_link, read_coordinates

ADDRESS_SEARCH = "https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates"
PLACE_SEARCH = "https://nominatim.openstreetmap.org/search"


def get_json(link, values, timeout=10):
    request = Request(f"{link}?{urlencode(values)}", headers={"User-Agent": "SolarSabha-student-project"})
    with urlopen(request, timeout=timeout) as reply:
        return json.load(reply)


def search_openstreetmap(text):
    found = get_json(PLACE_SEARCH, {"q": text, "format": "json", "limit": 1, "countrycodes": "in"})
    return (float(found[0]["lat"]), float(found[0]["lon"]), found[0]["display_name"], True) if found else None


def search_esri(text):
    values = {"singleLine": text, "f": "json", "maxLocations": 1, "outFields": "Addr_type", "location": "77.59,12.97", "countryCode": "IND"}
    found = get_json(ADDRESS_SEARCH, values)["candidates"]
    if not found or found[0]["score"] < 75:
        return None
    exact = found[0]["attributes"]["Addr_type"] in ("PointAddress", "StreetAddress", "Subaddress", "POI")
    return found[0]["location"]["y"], found[0]["location"]["x"], found[0]["address"], exact


def find_place(text):
    """(latitude, longitude, name, is it exact?) for a link, coordinates or an address, or None."""
    text = text.strip()[:600]
    name = text
    if "://" in text or "goo.gl" in text:
        name = open_short_link(text if "://" in text else f"https://{text}") or place_in_link(text)
    spot = read_coordinates(name)
    if spot:
        return (*spot, "the spot you picked", True)
    if len(name) < 3 or "://" in name:
        return None
    rough = None
    for search in (search_openstreetmap, search_esri):
        try:
            found = search(name)
        except (OSError, ValueError, LookupError, TypeError):
            continue
        if found and found[3]:
            return found
        rough = rough or found
    return rough
