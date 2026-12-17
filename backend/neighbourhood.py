"""Builds a real neighbourhood for the 3D view from OpenStreetMap.

We ask for everything in a small square around a spot, keep the buildings,
streets, water and green areas, and turn them into metres from the middle.
Then we pick the homes near the spot and work out which panels fit their roofs.
"""

import json
from math import cos, hypot, radians
from pathlib import Path

from backend.area import METRES_PER_DEGREE, inside
from backend.numbers import (
    FLOOR_HEIGHT_M,
    PANEL_ROW_GAP_M,
    PANEL_SIZE_M,
    ROOF_EDGE_M,
    USABLE_SHARE,
)
from backend.place import get_json

START_FILE = Path(__file__).parent.parent / "data" / "start_place.json"  # L&T South City, so the page opens at once
OSM = "https://api.openstreetmap.org/api/0.6/map.json"
OVERPASS = "https://overpass-api.de/api/interpreter"
REACH_DEGREES = 0.0024  # about 260 m each way
HOMES = {"yes", "apartments", "residential", "house", "detached", "terrace", "dormitory", "semidetached_house", "hostel"}
HOMES |= {"college", "university", "school"}  # campus roofs can take panels too
STREETS = {"trunk", "primary", "secondary", "tertiary", "residential", "living_street", "unclassified", "service"}
MOST_ROOFS, PICKED_AT_FIRST = 20, 6  # roofs that can take panels, and how many start with them
SAME_SPOT_M = 30  # a searched spot this close to a building means that building
PICK_WITHIN_M = 60  # after a search, don't select a building farther away than this


def fetch_map(lat, lon):
    """Everything OpenStreetMap has around a spot, or None if neither server answers."""
    west, south, east, north = lon - REACH_DEGREES, lat - REACH_DEGREES, lon + REACH_DEGREES, lat + REACH_DEGREES
    query = f"[out:json][timeout:20];(way({south},{west},{north},{east});>;);out;"
    for link, values in [(OSM, {"bbox": f"{west},{south},{east},{north}"}), (OVERPASS, {"data": query})]:
        try:
            return get_json(link, values, timeout=25)["elements"]
        except (OSError, ValueError, LookupError):
            continue
    return None


def size_of(outline):
    """Area of an outline that is already in metres (the shoelace formula)."""
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1]))) / 2


def middle_of(outline):
    return sum(x for x, _ in outline) / len(outline), sum(y for _, y in outline) / len(outline)


def floors_of(tags, area):
    """(floors, do we know it?). The map often doesn't say, so we guess from the size."""
    for key, per_floor in (("building:levels", 1), ("height", FLOOR_HEIGHT_M)):
        try:
            return min(max(round(float(tags[key].split()[0]) / per_floor), 1), 60), True
        except (KeyError, ValueError, IndexError):
            continue
    return (5 if area > 600 else 3 if area > 150 else 2), False


def read_map(elements, lat, lon):
    """Sort the map into buildings, streets, water and green areas, in metres."""
    squeeze = METRES_PER_DEGREE * cos(radians(lat))
    points = {e["id"]: (round((e["lon"] - lon) * squeeze, 1), round((e["lat"] - lat) * METRES_PER_DEGREE, 1)) for e in elements if e["type"] == "node"}
    tags_of = {e["id"]: e.get("tags", {}) for e in elements if e["type"] == "way"}
    for relation in (e for e in elements if e["type"] == "relation" and "building" in e.get("tags", {})):
        for member in relation["members"]:  # a courtyard building: its tags are on the group
            if member.get("role") == "outer" and member["ref"] in tags_of:
                tags_of[member["ref"]] = {**relation["tags"], **tags_of[member["ref"]]}
    place = {"buildings": [], "streets": [], "water": [], "green": []}
    for way in (e for e in elements if e["type"] == "way"):
        tags, line = tags_of[way["id"]], [points[n] for n in way["nodes"] if n in points]
        closed = len(line) > 3 and way["nodes"][0] == way["nodes"][-1]
        if "building" in tags and closed:
            outline = line[:-1]
            area = size_of(outline)
            if 12 < area < 40_000 and max(hypot(*p) for p in outline) < 400:
                floors, known = floors_of(tags, area)
                place["buildings"].append({"outline": outline, "floors": floors, "known": known, "home": tags["building"] in HOMES, "name": tags.get("name", "")[:60], "area": round(area)})
        elif tags.get("highway") in STREETS and len(line) > 1:
            place["streets"].append({"kind": tags["highway"], "line": line})
        elif closed and (tags.get("natural") in ("water", "wood", "scrub") or tags.get("leisure") in ("park", "garden", "pitch", "playground") or tags.get("landuse") in ("grass", "forest", "farmland", "orchard", "meadow")):
            place["water" if tags.get("natural") == "water" else "green"].append(line[:-1])
        elif "waterway" in tags and len(line) > 1:
            place["streets"].append({"kind": "water", "line": line})
    return place


def fits(x, y, outline):
    """Does a whole panel, with clear space around it, sit inside the roof?"""
    half_width, half_depth = PANEL_SIZE_M[0] / 2 + ROOF_EDGE_M, PANEL_SIZE_M[1] / 2 + ROOF_EDGE_M
    return all(inside(x + dx, y + dy, outline) for dx in (-half_width, 0, half_width) for dy in (-half_depth, 0, half_depth))


def panel_spots(outline):
    """Middles of the panels that fit on a roof, in rows facing south."""
    easts, norths = zip(*outline)
    spots, y = [], min(norths)
    while y < max(norths):
        x = min(easts)
        while x < max(easts):
            if fits(x, y, outline):
                spots.append((round(x, 2), round(y, 2)))
                x += PANEL_SIZE_M[0] + 0.03  # the next panel touches this one
            else:
                x += 0.5
        y += PANEL_ROW_GAP_M
    return spots


def leave_room(spots, outline):
    """Keep the share of panels we can really use, and leave the middle of the roof
    free. That is where stairs, lift rooms and water tanks usually are."""
    x, y = middle_of(outline)
    outside_first = sorted(spots, key=lambda spot: -hypot(spot[0] - x, spot[1] - y))
    return sorted(outside_first[: int(len(spots) * USABLE_SHARE)], key=lambda spot: (spot[1], spot[0]))


def metres_to(building):
    """Metres from the spot (0, 0) to the building: 0 inside, else to its nearest wall."""
    outline = building["outline"]
    if inside(0, 0, outline):
        return 0
    gaps = []
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        dx, dy = bx - ax, by - ay
        along = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy or 1)))
        gaps.append(hypot(ax + along * dx, ay + along * dy))
    return min(gaps)


def find_roofs(buildings, searched_spot=False):
    """Mark the buildings that can take panels, and pick some to start with.

    After a search only the building at the spot is picked. On the opening page,
    several of the biggest ones near the spot are.
    """
    # The building you searched for counts even if it isn't a home (a college, a mall).
    searched = min(buildings, key=metres_to, default=None)
    if searched and metres_to(searched) <= SAME_SPOT_M:
        searched["searched"] = True
    else:
        searched = None

    homes = [b for b in buildings if b is searched or (b["home"] and b["area"] >= 60 and metres_to(b) < 270)]
    if searched_spot:
        roofs = sorted(homes, key=metres_to)[:MOST_ROOFS]  # the nearest, so yours can be clicked
    else:
        roofs = sorted(homes, key=lambda b: (b is not searched, -b["area"]))[:MOST_ROOFS]
    for building in roofs:
        building["panels"] = leave_room(panel_spots(building["outline"]), building["outline"])
        building["picked"] = False

    if searched_spot:
        nearest = min(roofs, key=metres_to, default=None)
        if nearest and metres_to(nearest) <= PICK_WITHIN_M and (searched is None or nearest is searched):
            nearest["picked"] = bool(nearest["panels"])
    else:
        near = min((metres_to(b) for b in homes), default=0) + 150  # in a big complex the pin can be far from every tower
        here = [b for b in roofs if metres_to(b) == 0]
        big_enough = (here or sorted(roofs, key=lambda b: -b["area"]) or [{"area": 0}])[0]["area"] / 4
        left = PICKED_AT_FIRST
        for building in roofs:
            wanted = building is searched or (metres_to(building) < near and building["area"] >= big_enough)
            building["picked"] = bool(building["panels"]) and left > 0 and wanted
            left -= building["picked"]
    return [b for b in roofs if b["panels"]]


def build_place(lat, lon, name, elements):
    """The whole scene for one spot, or None if no homes are mapped there."""
    place = read_map(elements, lat, lon)
    if not find_roofs(place["buildings"], searched_spot=True):
        return None
    return {**place, "name": name, "centre": [lat, lon], "pin": True}


def start_place():
    place = json.loads(START_FILE.read_text())
    find_roofs(place["buildings"])
    return place
