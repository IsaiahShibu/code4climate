"""Puts a 3D page together: the three.js library, our shared code and the data.

Our copy of three.js is in vendor/, so the 3D view doesn't need it from the internet.
"""

import base64
import json
from pathlib import Path

from backend.numbers import CO2_KG_PER_UNIT, FLOOR_HEIGHT_M, PANEL_SIZE_M, PANEL_WATTS, RETAIL_RATE, UNITS_PER_KW_YEAR

HERE = Path(__file__).parent.parent / "web"
LIBRARY = {
    "three": HERE / "vendor" / "three.module.js",
    "OrbitControls": HERE / "vendor" / "OrbitControls.js",
    "RoomEnvironment": HERE / "vendor" / "RoomEnvironment.js",
    "scenekit": HERE / "scenekit.js",
}


def library_links():
    """Pack each code file into a link the page can import without a server."""
    links = {name: "data:text/javascript;base64," + base64.b64encode(file.read_bytes()).decode() for name, file in LIBRARY.items()}
    return json.dumps({"imports": links})


def fill_page(page, data):
    """Put the library links and our data into a 3D page.

    Building names come from a public map, so every "<" is written in code. That
    way a name can never close our script and run as one of its own.
    """
    text = page.read_text().replace("__IMPORTS__", library_links())
    return text.replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))


def neighbourhood_html(place):
    """The 3D page for a place that backend/neighbourhood.py has built."""
    numbers = {"floorHeight": FLOOR_HEIGHT_M, "panelSize": PANEL_SIZE_M, "panelWatts": PANEL_WATTS, "unitsPerKw": UNITS_PER_KW_YEAR, "rate": RETAIL_RATE, "co2": CO2_KG_PER_UNIT}
    return fill_page(HERE / "neighbourhood.html", {**place, **numbers})
