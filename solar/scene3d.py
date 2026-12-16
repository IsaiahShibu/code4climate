"""Prepares the 3D view of the demo block.

The measurements and the panel positions come from the roof maths in roof.py.
scene3d.html does the drawing, with the three.js library. Our copy of three.js
is in vendor/, so the 3D view works without the internet.
"""

import base64
import json
from pathlib import Path

from solar.numbers import (
    DEMO_FLOORS,
    DEMO_NEIGHBOUR,
    DEMO_PARKING_BAYS,
    DEMO_ROOF,
    DEMO_TANK,
    FLOOR_HEIGHT_M,
)
from solar.roof import neighbour_box, study_roof, tank_box

PAGE = Path(__file__).parent / "scene3d.html"
BAR = Path(__file__).parent / "scene_bar.html"  # the buttons and sun slider
VENDOR = Path(__file__).parent / "vendor"

# The name the page imports, and the file it comes from.
LIBRARY = {
    "three": "three.module.js",
    "OrbitControls": "OrbitControls.js",
    "RoomEnvironment": "RoomEnvironment.js",
}


def library_links():
    """Pack each library file into a link the page can import without a server."""
    links = {}
    for name, file in LIBRARY.items():
        code = base64.b64encode((VENDOR / file).read_bytes()).decode()
        links[name] = f"data:text/javascript;base64,{code}"
    ours = base64.b64encode((Path(__file__).parent / "scenekit.js").read_bytes()).decode()
    links["scenekit"] = f"data:text/javascript;base64,{ours}"
    return json.dumps({"imports": links})


def panels_on_roof():
    """Turn the sunny 1 m squares into panels: (east, north, length in metres).

    Two squares next to each other, south to north, make one 2 m panel.
    """
    length, width = DEMO_ROOF["length"], DEMO_ROOF["width"]
    tank = tank_box(length, width, **DEMO_TANK)
    neighbour = neighbour_box(length, width, **DEMO_NEIGHBOUR)
    squares, shade, _ = study_roof(length, width, tank, neighbour)
    free = set(squares) - set().union(*shade.values())

    panels = []
    for x, y in sorted(free):
        if (x, y) not in free:
            continue  # already used by the panel below it
        if (x, y + 1) in free:
            free.remove((x, y + 1))
            panels.append((x, y + 0.5, 2))
        else:
            panels.append((x, y, 1))
    return panels


def scene_html():
    length, width = DEMO_ROOF["length"], DEMO_ROOF["width"]
    data = {
        "length": length,
        "width": width,
        "floors": DEMO_FLOORS,
        "floorHeight": FLOOR_HEIGHT_M,
        "tank": tank_box(length, width, **DEMO_TANK),
        "neighbour": neighbour_box(length, width, **DEMO_NEIGHBOUR),
        "bays": DEMO_PARKING_BAYS,
        "panels": panels_on_roof(),
    }
    return fill_page(PAGE, data)


def fill_page(page, data):
    """Put the library links, the buttons and our numbers into a 3D page."""
    text = page.read_text().replace("__IMPORTS__", library_links()).replace("__BAR__", BAR.read_text())
    return text.replace("__DATA__", json.dumps(data))
