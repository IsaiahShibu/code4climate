"""L&T South City in 3D: real building outlines standing on a satellite photo.

The outlines come from OpenStreetMap and are saved in data/. The photo is
loaded from Esri while the page is open, so only the photo needs the internet.
"""

import json
from math import cos, radians
from pathlib import Path

from solar.numbers import FLOOR_HEIGHT_M, GUESSED_FLOORS
from solar.scene3d import library_links

BUILDINGS_FILE = Path(__file__).parent.parent / "data" / "southcity.json"
PAGE = Path(__file__).parent / "realmap.html"

# The area in the photo, in degrees.
WEST, SOUTH, EAST, NORTH = 77.5860, 12.8830, 77.5945, 12.8915
PHOTO_LINK = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
    f"?bbox={WEST},{SOUTH},{EAST},{NORTH}&bboxSR=4326&size=2048,2048&format=jpg&f=image"
)


def load_buildings():
    """Each building with its height. If the map has no floor count, we guess."""
    buildings = json.loads(BUILDINGS_FILE.read_text())["buildings"]
    for building in buildings:
        building["height"] = (building["floors"] or GUESSED_FLOORS) * FLOOR_HEIGHT_M
    return buildings


def load_neighbours():
    """The buildings around the complex. Most have no floor count, so we vary 2 to 4."""
    around = json.loads(BUILDINGS_FILE.read_text())["around"]
    return [
        {"height": (b["floors"] or 2 + i % 3) * FLOOR_HEIGHT_M, "outline": b["outline"]}
        for i, b in enumerate(around)
    ]


def metres(lon, lat):
    """Metres east and north of the middle of the photo."""
    degree = 111_000  # one degree of latitude, roughly
    east = (lon - (WEST + EAST) / 2) * degree * cos(radians(SOUTH))
    north = (lat - (SOUTH + NORTH) / 2) * degree
    return round(east, 1), round(north, 1)


def closeup():
    """A sharper photo of just the complex, and where it sits in metres."""
    points = [point for building in load_buildings() for point in building["outline"]]
    lons, lats = zip(*points)
    west, east, south, north = min(lons) - 0.0002, max(lons) + 0.0002, min(lats) - 0.0002, max(lats) + 0.0002
    link = PHOTO_LINK.split("?")[0] + f"?bbox={west},{south},{east},{north}&bboxSR=4326&size=1024,1024&format=jpg&f=image"
    return {"photo": link, "low": metres(west, south), "high": metres(east, north)}


def south_city_html():
    corner_east, corner_north = metres(EAST, NORTH)
    data = {
        "photo": PHOTO_LINK,
        "closeup": closeup(),
        "width": 2 * corner_east,
        "depth": 2 * corner_north,
        "buildings": [
            {"height": b["height"], "outline": [metres(*point) for point in b["outline"]]}
            for b in load_buildings()
        ],
        "around": [
            {"height": b["height"], "outline": [metres(*point) for point in b["outline"]]}
            for b in load_neighbours()
        ],
    }
    page = PAGE.read_text().replace("__IMPORTS__", library_links())
    return page.replace("__DATA__", json.dumps(data))
